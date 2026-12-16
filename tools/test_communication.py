"""Check the final communication-page links without invoking draw.io."""
from collections import Counter
from html import unescape
import re
import unittest

from build_communication import STATE, communication_pages, integrated, project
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
            if arrow not in ('←', '→'):
                raise AssertionError(f'Unknown message direction: {header}')
            rest = unescape(body.replace('<br>', ' '))
            ends = tuple(edge[key].split('.')[0] for key in ('source', 'target'))
            yield edge['id'], number, ends if arrow == '→' else ends[::-1], rest


class CommunicationTests(unittest.TestCase):
    def test_event_request_and_reply(self):
        pair = [row for row in messages('UC-01') if row[1] in ('1', '2')]
        self.assertEqual(len({row[0] for row in pair}), 1)
        self.assertCountEqual([row[1:] for row in pair], [
            ('1', ('a1', 'ui'), ': Add event request'),
            ('2', ('ui', 'a1'), ': return Event form'),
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

    def test_every_sequence_message_reaches_its_receiver(self):
        for uc, (_, _, rows) in SEQ.items():
            with self.subTest(uc=uc):
                expected = Counter()
                for kind, *args in rows:
                    if kind in ('m', 'r', 'a', 'c'):
                        src, dst, msg = args
                        num, body = msg.split(': ', 1)
                        prefix = {'m': '', 'r': 'return ', 'a': '«signal» ', 'c': '«create» '}[kind]
                        expected[num, (src, dst), prefix + body] += 1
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
            ('UC-09', ('rt', 'recheck'), ('rt', 'setPublishedAt')),
        ):
            with self.subTest(uc=uc, before=before):
                numbers = {(dst, rest.split(': ', 1)[1]): int(n) for _, n, (_, dst), rest in messages(uc)}
                self.assertLess(numbers[before], numbers[after])

    def test_detail_panels_preserve_each_uc_link_including_created_instances(self):
        actual = Counter()
        for page in integrated()[1:]:
            names = {v['id']: v['meta']['name'] for v in page.items if v['kind'] == 'object'}
            for link in (v for v in page.items if v['kind'] == 'link'):
                pair = tuple(sorted(names[link[end]] for end in ('source', 'target')))
                for uc in link['meta']['usecases']:
                    actual[uc, pair] += 1
        expected = set()
        for uc, (_, parts, rows) in SEQ.items():
            names = {k: name for k, name, _ in parts}
            for kind, *args in rows:
                if kind in ('m', 'r', 'a', 'c'):
                    expected.add((uc, tuple(sorted((names[args[0]], names[args[1]])))))
        self.assertEqual(actual, Counter(expected))
