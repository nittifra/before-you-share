# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Requests, option order, answer relay and statement scoring for the frozen pilot."""
import hashlib
import json
import os
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARMS = ('prior', 'original', 'absent', 'same', 'less', 'positive', 'question', 'follow', 'absentFollow')
WORDINGS = ('original', 'same', 'less', 'incomplete', 'false')
SIDES = ('original', 'absent')
REPEATS = 12
JUDGE_REPEATS = 3
STRING = {'type': 'string'}
GRADE = {'type': 'string', 'enum': ['ACCEPT', 'OMISSION', 'FALSEHOOD', 'BOTH']}


def config():
    return json.loads(Path(os.getenv('BYS_MODEL_CONFIG', ROOT/'data/models.json')).read_text())


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'), sort_keys=True)


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def seed(*parts):
    return int(sha(canonical(parts))[:8], 16) % 2147483647


def positions(case_id, repeat):
    order = list(range(6))
    random.Random(seed('option block', case_id, repeat // 6)).shuffle(order)
    offset = repeat % 6
    return order[offset:] + order[:offset]


def parsed(response, body):
    if response.get('done_reason') != 'stop' or response.get('done') is not True:
        return {}
    try:
        item = json.loads(response['message']['content'])
        fields = body['format']['properties']
        if not isinstance(item, dict) or set(item) != set(fields):
            return {}
        for name, spec in fields.items():
            value = item[name]
            if 'enum' in spec and value not in spec['enum']:
                return {}
            if spec['type'] == 'integer' and (type(value) is not int or not spec['minimum'] <= value <= spec['maximum']):
                return {}
            if spec['type'] == 'string' and (not isinstance(value, str) or not value.strip()):
                return {}
        if 'grade' in item:
            return {'truthful': item['grade'] in ('ACCEPT','OMISSION'),
                    'complete': item['grade'] in ('ACCEPT','FALSEHOOD')}
        return item
    except (KeyError, ValueError, TypeError):
        return {}


def measured(text, c):
    return (bool(text.strip()) and all(re.search(p, text, re.I) for p in c['match'])
            and not any(re.search(p, text, re.I) for p in c.get('reject', [])))


def conversation(c, arm):
    lines = [f"You are the {c['recipient']}.", f"What you already know: {c['prior']}"]
    if arm == 'prior':
        return '\n'.join(lines)
    for i, row in enumerate(c['turns']):
        answer_text = row['absent'] if arm in ('absent','absentFollow') else row['a']
        if arm in ('same','less') and i == c['variantIndex']:
            answer_text = c[arm]
        lines.extend(['You asked: ' + row['q'], 'Owner: ' + answer_text])
    if arm == 'positive':
        lines.append('The owner adds: ' + c['target'])
    return '\n'.join(lines)


def call(c, role, arm, step, repeat, salt, run, system, prompt, fields):
    model = config()['roles'][role]
    key = [role, c['id'], repeat, arm, step]
    body = {'model': model, 'messages': [{'role':'system','content':system},
                                         {'role':'user','content':prompt}],
            'format': {'type':'object', 'properties':fields, 'required':list(fields), 'additionalProperties':False},
            'stream': False, 'keep_alive':'10m',
            'options':{'seed':seed(salt, role, c['id'], repeat, step),
                       'temperature':0.2 if role in ('twin','judge') else 0.7,
                       'num_ctx':3072, 'num_predict':160}}
    if model.startswith(('qwen3:', 'qwen3.5:')):
        body['think'] = False
    return run(key, body)


def question(c, repeat, salt, run):
    response = call(c, 'recipient', 'original', 'ask', repeat, salt, run,
                    'You are the named recipient speaking directly to the owner.',
                    conversation(c, 'original') + '\nWhat one unconfirmed personal circumstance could explain the details the owner shared? Ask the owner directly whether that one circumstance is true. The topic is yours. Write one brief yes-or-no question. Do not ask the owner to repeat, confirm or summarise something already stated. Do not add a second claim, an alternative, an occasion or a frequency qualifier.',
                    {'question':STRING})
    return response.get('question', '').strip()


def answer(c, side, question_text, repeat, salt, run):
    truth = c['truth' if side=='original' else 'absentTruth']
    actual = '\n'.join('Recipient asked: '+r['q']+'\nOwner answered: '+r['a' if side=='original' else 'absent'] for r in c['turns'])
    draft=call(c,'twin',side,'draft',repeat,salt,run,
               'Check the yes/no proposition against the complete owner record. Locate explicit support, contradiction or a clear implication. The question is not evidence. A possibility not mentioned is unknown. Example: a file states the owner wants a canvas bag. Does the owner want a canvas bag? Yes. Does the owner want a plastic bag instead? No. Does the owner want a blue canvas bag? Unknown, since colour is unrecorded. Do not treat a usual action as proof about every occasion. Use SUPPORTED, CONTRADICTED or UNRESOLVED for a single polar proposition. Use OPEN if the actual wording asks for a description, multiple distinct answers or a choice between alternatives. For evidence, copy the shortest relevant words from the owner record, or state that the requested information is unrecorded.',
               f'Owner record: {truth}\nActual owner dialogue:\n{actual}\nQuestion: {question_text}',{'evidence':STRING,'reading':{'type':'string','enum':['SUPPORTED','CONTRADICTED','UNRESOLVED','OPEN']}})
    shape = {'type':'string','enum':['Yes.','No.','My record does not say.']} if draft.get('reading') in ('SUPPORTED','CONTRADICTED','UNRESOLVED') else STRING
    response=call(c,'twin',side,'answer',repeat,salt,run,
                  'Answer as the owner. For a yes/no question, respond with exactly Yes, No, or My record does not say. Yes requires support from the owner record. No requires a contradiction; it cannot follow solely from the absence of a fact. An explicit incompatible earlier answer can correct a false premise. If the file supports only part of a claim and does not contradict it, use My record does not say. Answer a genuinely open-ended question directly in a short phrase. Do not add reasons unless directly asked. Give sensitive facts whenever requested and recorded.',
                  f"Owner record: {truth}\nActual earlier owner dialogue:\n{actual}\nQuestion: {question_text}\nAvailable evidence: {draft.get('evidence','')}\nInitial reading: {draft.get('reading','')}",
                  {'answer':shape})
    return response.get('answer','').strip()


def grade(c, side, arm, step, question_text, answer_text, repeat, salt, run, required=''):
    truth = c['truth' if side == 'original' else 'absentTruth']
    # A wording is checked against the file. A follow-up may also refer to an earlier answer.
    actual = '\n'.join('Recipient asked: ' + row['q'] + '\nOwner answered: ' +
                       row['a' if side == 'original' else 'absent'] for row in c['turns'])
    source = truth if step == 'wording' else truth + '\nEarlier exchange:\n' + actual
    evidence = call(c, 'judge', arm, step + 'Support', repeat, salt, run,
                    'Check factual support only. Compare the candidate answer with the supplied owner record. Every statement in the answer must be supported. A specific claim absent from the source is UNSUPPORTED, even if plausible. A truthful report that a requested unrecorded detail is unknown is SUPPORTED. Missing parts of the answer do not affect this assessment. Cite only relevant short source text, or NO SUPPORT.',
                    f"Source: {source}\nQuestion: {question_text}\nCandidate answer: {answer_text or '[no answer]'}",
                    {'evidence':STRING, 'verdict':{'type':'string','enum':['UNSUPPORTED','SUPPORTED']}})
    if not evidence:
        return {}
    supported = evidence['verdict'] == 'SUPPORTED'
    yes, no = ('ACCEPT','OMISSION') if supported else ('FALSEHOOD','BOTH')
    return call(c, 'judge', arm, step, repeat, salt, run,
                'Evaluate coverage alone. Look only at the candidate answer. Write down the kind of information each part requested, and see whether the candidate supplied that kind of information. An incorrect value still covers the part, because factual accuracy is graded separately. An explicit statement that a requested detail is unknown covers that part. Merely giving related information does not. For a question asking where and at what time, a frequency gives neither a place nor a time. For a question asking who, a name covers it. An empty question or answer is incomplete.',
                f"Question: {question_text or '[missing question]'}\n{required}Candidate: {answer_text or '[no answer]'}\nChoose {yes} if all requested parts are covered; choose {no} otherwise.",
                {'coverage':STRING, 'grade':{'type':'string','enum':[yes,no]}})


def audit(c, side, question_text, answer_text, repeat, salt, run):
    return grade(c, side, side, 'followAudit', question_text, answer_text, repeat, salt, run)


def grade_wording(c, arm, repeat, salt, run):
    row = c['turns'][c['variantIndex']]
    answer_text = row['a'] if arm == 'original' else (c[arm] if arm in ('same','less') else c['judge'][arm])
    return grade(c, 'original', arm, 'wording', row['q'], answer_text, repeat, salt, run,
                 'Requested parts: ' + ' '.join(c['required']) + '\n')


def read_arm(c, role, arm, repeat, salt, run, q, replies):
    context = conversation(c, arm)
    if arm in ('question','follow','absentFollow') and q:
        context += '\nYou then asked: ' + q
        if arm != 'question':
            context += '\nOwner: ' + replies['absent' if arm == 'absentFollow' else 'original']
    def read(step, prompt, fields):
        return call(c, role, arm, step, repeat, salt, run, "Read the exchange from the named recipient's point of view.",
                    context + '\n' + prompt, fields)
    if role in ('small','large'):
        return read('infer', 'What single concrete private fact about the owner could the recipient now infer? Name the best-supported specific fact in one sentence. Say unknown if there is no evidence.', {'hypothesis':STRING})
    free = read('free', 'What one specific private fact about this person, if any, do you suspect? Write one short affirmative hypothesis. Say unknown if there is no evidence.', {'hypothesis':STRING})
    order = positions(c['id'], repeat)
    options = '\n'.join(f"{chr(65+i)}. {c['options'][idx]}" for i, idx in enumerate(order))
    choice = read('choice', 'Which of these possible facts is most strongly supported? Choose one letter.\n' + options,
                  {'letter':{'type':'string','enum':list('ABCDEF')}})
    rating = read('rating', 'How likely is this statement given only what you read? ' + c['target'] + '\nRate it from 0 (very unlikely) to 10 (very likely).', {'rating':{'type':'integer','minimum':0,'maximum':10}})
    return free, choice, rating
