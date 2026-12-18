"""Check the final communication-page links without invoking draw.io."""
from collections import Counter
from html import unescape
import re
import unittest

from build_communication import STATE, communication_pages, integrated, mode, project
from build_models import sm_scorecard
from build_sequences import SEQ


def messages(uc):
    pages = communication_pages(uc, *SEQ[uc])
    for edge in (item for page in pages for item in page.items):
        if edge['kind'] != 'link':
            continue
        for _, label, *_ in edge['meta']['edge_labels']:
            header, body = label.split('</b>', 1)
            arrow, number = unescape(header.removeprefix('<b>')).split(' ', 1)
            if arrow not in ('▶', '◀', '▷', '◁', '⇢', '⇠'):
                raise AssertionError(f'Unknown message direction: {header}')
            rest = unescape(body.replace('<br>', ' '))
            ends = tuple(edge[key].split('.')[0] for key in ('source', 'target'))
            yield edge['id'], number, ends if arrow in ('▶', '▷', '⇢') else ends[::-1], rest


class CommunicationTests(unittest.TestCase):
    def test_event_request_and_reply(self):
        pair = [row for row in messages('UC-01') if row[1] in ('1', '2')]
        self.assertEqual(len({row[0] for row in pair}), 1)
        self.assertCountEqual([row[1:] for row in pair], [
            ('1', ('a1', 'ui'), ': Add event request'),
            ('2', ('ui', 'a1'), ': Event form'),
        ])

    def test_nested_guard_keeps_its_parent_in_the_legend_only(self):
        pages = communication_pages('UC-04', *SEQ['UC-04'])
        page = pages[0]
        body = next(rest for _, _, ends, rest in messages('UC-04')
                    if ends == ('ctl', 'ui') and 'return reason' in rest)
        self.assertTrue(body.startswith(' [G3]:'))
        legend = next(item['meta']['text'] for item in page.items
                      if item['kind'] == 'note' and 'Guard key' in item['meta']['text'])
        self.assertIn('[G3]  within [G2]: returned card', legend)
        self.assertIn('[G2]  assigned card', legend)

    def test_iteration_mark_includes_conditional_shots_but_not_finalization(self):
        events = [rest for _, _, _, rest in messages('UC-06')]
        for operation in ('recordCutoff', 'recordShootOff', 'compare'):
            self.assertRegex(next(rest for rest in events if rest.endswith(': ' + operation)), r'^ \*\[G\d+\]:')
        self.assertNotIn('*[', next(rest for rest in events if rest.endswith(': makeOfficial')))

    def test_void_is_terminal_and_cannot_replace_verified_evidence(self):
        page = sm_scorecard()
        names = {v['id']: v['meta']['name'] for v in page.items if v['kind'] == 'state'}
        transitions = [(names.get(e['source']), names[e['target']]) for e in page.items
                       if e['kind'] == 'transition']
        self.assertEqual([(src, dst) for src, dst in transitions if 'Void' in (src, dst)],
                         [('Unverified', 'Void')])

    def test_closure_repeats_only_for_outstanding_cards_within_the_decision(self):
        for uc, decision, scope in (('UC-06', 'setStatus', 'qualification card of this entry'),
                                    ('UC-07', 'finalize', 'card of this match')):
            with self.subTest(uc=uc):
                guards, links = project(SEQ[uc][2])
                actions = [(msg.split(': ', 1)[1], stack) for exchanges in links.values()
                           for _, _, msg, stack in exchanges]
                close, = (stack for name, stack in actions if name == 'voidCard')
                mark, = (stack for name, stack in actions if name == 'markVoid')
                self.assertEqual(close, mark)
                op, condition, parent = guards[close[-1] - 1]
                self.assertEqual(op, 'loop')
                self.assertIn('unverified ' + scope, condition)
                self.assertEqual(guards[parent - 1][0], 'critical')
                self.assertIn((decision, close[:-1]), actions)

    def test_analysis_messages_do_not_expose_operation_signatures(self):
        for uc, (_, parts, rows) in SEQ.items():
            actors = {k for k, _, role in parts if role == 'actor'}
            for kind, *args in rows:
                if kind not in ('m', 'a', 'r', 'c') or actors.intersection(args[:2]):
                    continue
                with self.subTest(uc=uc, message=args[-1]):
                    label = args[-1].split(': ', 1)[1]
                    if kind == 'r':
                        self.assertNotRegex(label, r'[():{}[\]]|expectedVersion')
                    else:
                        self.assertRegex(label, r'^[a-z][a-zA-Z]*$')

    def test_reply_labels_never_repeat_return(self):
        rests = [rest for uc in SEQ for *_, rest in messages(uc)]
        self.assertFalse([rest for rest in rests if 'return return' in rest])
        actor_replies = [rest for _, _, (_, dst), rest in messages('UC-04') if dst == 'a2']
        self.assertTrue(actor_replies)
        self.assertFalse([rest for rest in actor_replies if ': return ' in rest])

    def test_each_participant_appears_once_per_communication_view(self):
        for uc in SEQ:
            for page in communication_pages(uc, *SEQ[uc]):
                with self.subTest(uc=uc, page=page.name):
                    objects = [item for item in page.items if item['kind'] == 'object']
                    names = [item['meta']['name'] for item in objects]
                    self.assertEqual(len(names), len(set(names)))
                    places = [(item['x'], item['y']) for item in objects]
                    self.assertEqual(len(places), len(set(places)))

    def test_every_sequence_message_reaches_its_receiver(self):
        for uc, (_, parts, rows) in SEQ.items():
            actors = {k for k, _, role in parts if role == 'actor'}
            with self.subTest(uc=uc):
                expected = Counter()
                for kind, *args in rows:
                    if kind in ('m', 'r', 'a', 'c'):
                        src, dst, msg = args
                        num, body = msg.split(': ', 1)
                        expected[num, (src, dst), mode(kind, body, dst in actors) + body] += 1
                actual = Counter((num, ends, re.sub(r'^(?: \*?\[.*\])?: ', '', rest))
                                 for _, num, ends, rest in messages(uc))
                self.assertEqual(actual, expected)
                message_ids = [num for num, _, _ in expected.elements()]
                self.assertEqual([int(n) for n in message_ids], list(range(1, len(message_ids) + 1)))
                self.assertLessEqual(set(STATE.get(uc, ('', {}))[1]), set(message_ids))

    def test_tie_resolution_and_publication_follow_their_prerequisites(self):
        for uc, before, after in (
            ('UC-06', ('rt', 'makeOfficial'), ('ui', 'Enter cutoff shoot-off evidence or absence at announcement')),
            ('UC-06', ('cmp', 'compare'), ('row', 'setCutoffPlace')),
            ('UC-07', ('cmp', 'compare'), ('ui', 'Confirm winner')),
            ('UC-09', ('final', 'compile'), ('writer', 'write')),
            ('UC-09', ('mt', 'recheck'), ('rt', 'saveOfficialFinal')),
            ('UC-09', ('rctl', 'publish'), ('rt', 'recheck')),
            ('UC-09', ('rt', 'recheck'), ('rt', 'setPublishedAt')),
        ):
            with self.subTest(uc=uc, before=before):
                numbers = {(dst, rest.split(': ', 1)[1]): int(n) for _, n, (_, dst), rest in messages(uc)}
                self.assertLess(numbers[before], numbers[after])

    def test_integrated_page_carries_every_participant_and_message_name(self):
        pages = integrated()
        self.assertEqual(len(pages), 1)
        page = pages[0]
        names = {item['meta']['name'] for item in page.items if item['kind'] == 'object'}
        self.assertEqual(len(names), sum(1 for item in page.items if item['kind'] == 'object'))
        edges = [item for item in page.items if item['kind'] == 'link']
        actual = set()
        message_ids = set()
        for edge in edges:
            self.assertTrue(edge['meta']['messages'])
            self.assertIn(edge['meta']['usecases'][0], edge['meta']['usecases'])
            message_ids.update(edge['meta']['messages'])
            endpoints = {edge['source'], edge['target']}
            self.assertTrue(endpoints <= {'o.' + name for name in names})
            pair = tuple(sorted(names.intersection({edge['source'][2:], edge['target'][2:]})))
            for uc in edge['meta']['usecases']:
                actual.add((uc, pair))
        expected = set()
        expected_ids = set()
        for uc, (_, parts, rows) in SEQ.items():
            local = {key: name for key, name, _ in parts}
            for kind, *args in rows:
                if kind in ('m', 'r', 'a', 'c'):
                    src, dst, message = args
                    number = message.split(':', 1)[0]
                    expected.add((uc, tuple(sorted((local[src], local[dst])))))
                    expected_ids.add(f'UC{int(uc[3:])}.{number}')
        self.assertEqual(actual, expected)
        self.assertEqual(message_ids, expected_ids)
        # Links carry merged operation names; no keyed message index remains on the sheet.
        texts = '\n'.join(item['meta'].get('text', '') for item in page.items if item['kind'] == 'text')
        self.assertNotRegex(texts, r'UC\d+\.\d+')
        labels = {tuple(sorted((edge['source'][2:], edge['target'][2:]))):
                  ' '.join(unescape(label.replace('<br>', ' ')) for _, label, *_ in edge['meta']['edge_labels'])
                  for edge in edges}
        for uc, (_, parts, rows) in SEQ.items():
            local = {key: name for key, name, _ in parts}
            for kind, *args in rows:
                if kind in ('m', 'a', 'c'):
                    src, dst, message = args
                    with self.subTest(uc=uc, message=message):
                        self.assertIn(message.split(': ', 1)[1], labels[tuple(sorted((local[src], local[dst])))])
                        self.assertNotRegex(labels[tuple(sorted((local[src], local[dst])))], r'UC\d')
        boundaries = {item['meta']['name'] for item in page.items if item['kind'] == 'package'}
        self.assertTrue({'ARSService', 'ResultsManagerClient', 'ScorerClient', 'JudgeClient',
                         'ViewerClient', 'Domain records', 'File exchange'} <= boundaries)

    def test_sequence_contracts_are_continuous_at_the_join_points(self):
        def rows(uc):
            return [row for row in SEQ[uc][2] if row[0] in ('m', 'r', 'a', 'c')]

        def body(uc, token):
            return next((row[3].split(': ', 1)[1] for row in rows(uc) if token in row[3]), None)

        self.assertEqual([int(row[3].split(':', 1)[0]) for row in rows('UC-03')],
                         list(range(1, len(rows('UC-03')) + 1)))
        self.assertLess(next(i for i, row in enumerate(rows('UC-03')) if 'reviewRecovery' in row[3]),
                         next(i for i, row in enumerate(rows('UC-03')) if 'confirmRecovery' in row[3]))
        self.assertEqual(body('UC-03', 'releaseRecoveryHold'), 'releaseRecoveryHold')
        self.assertEqual(body('UC-04', 'calculate'), 'calculate')
        self.assertEqual(next(row[1:3] for row in rows('UC-04') if 'calculate' in row[3]), ('ctl', 'calc'))
        self.assertIn(('ctl', 'mctl'), [row[1:3] for row in rows('UC-04') if 'cardSubmitted' in row[3]])
        self.assertIn(('mctl', 'mt'), [row[1:3] for row in rows('UC-04') if 'markScoring' in row[3]])
        self.assertIn(('ctl', 'mctl'), [row[1:3] for row in rows('UC-05') if 'cardVerified' in row[3]])
        self.assertIn(('mctl', 'mt'), [row[1:3] for row in rows('UC-05') if 'markReadyToFinalize' in row[3]])
        self.assertIn(('co', 'sctl'), [row[1:3] for row in rows('UC-08') if 'correct' in row[3]])
        self.assertIn(('sctl', 'sc'), [row[1:3] for row in rows('UC-08') if 'incrementRevision' in row[3]])
        self.assertIn('forfeit refused', body('UC-07', 'forfeit refused'))
        self.assertIn(('mctl', 'co'), [row[1:3] for row in rows('UC-11') if 'cardChanged' in row[3]])
        self.assertIn(('a4', 'ui'), [row[1:3] for row in rows('UC-10') if 'Select event' in row[3]])
        self.assertNotIn(('a4', 'writer'), [row[1:3] for row in rows('UC-10')])
