"""RDS-only metadata and glossary text; attribute names/types come from ENTITIES."""

TITLE = 'Requirement & Design Specification'
SYSTEM = 'Archery Recorder System (ARS)'
TOPIC = ('Architectural and detailed design for a competition result recording system for archery '
         'events at regional Olympic tournaments with approximately 100 participating athletes.')
# Student IDs stay out of the public repo: set ARS_PRIVATE=1 with a gitignored tools/members_local.py
# (IDS = {'name': 'HE......'}) to build the submission copy.
_NAMES = ('Đỗ Khắc Trung', 'Lý Văn Hiến', 'Đỗ Trí Quân', 'Nguyễn Đình Phong', 'Nông Tuấn Anh')
_IDS = {}
if __import__('os').environ.get('ARS_PRIVATE'):
    from members_local import IDS as _IDS
MEMBERS = tuple((_IDS.get(n, ''), n) for n in _NAMES)
RELEASE_DATES = {
    '1.0': '04/12/2026',
    '1.1': '07/12/2026',
    '1.2': '08/12/2026',
    '1.3': '09/12/2026',
    '1.4': '16/12/2026',
    '1.5': '17/12/2026',
    '1.6': '17/12/2026',
    '1.7': '18/12/2026',
}
_M1, _M2, _OWNER, _M4, _M5 = _NAMES
CHANGES = (
    ('1.0', 'A', _OWNER, '1–2. Wrote the BRD and drew the activity diagram for the tournament workflow.'),
    ('1.0', 'A', _OWNER, '3–4. Identified actors, drew the use case diagram and wrote the use case descriptions.'),
    ('1.0', 'A', _OWNER, '5–6. Specified user and external interfaces, non-functional requirements and quality priorities.'),
    ('1.0', 'A', _OWNER, '7.a. Modeled the system context, external and boundary classes, entity relationships and control hierarchy.'),
    ('1.0', 'A', _OWNER, '7.b. Drew communication and sequence diagrams for each use case and state diagrams for state-dependent controls.'),
    ('1.0', 'A', _OWNER, '8–9. Integrated the communication diagrams into a preliminary architecture and mapped analysis classes to design classes.'),
    ('1.0', 'A', _OWNER, '10–11. Evaluated the design, proposed improvements and documented the architectural views.'),
    ('1.0', 'A', _OWNER, '12–13. Specified class attributes and operations. Classified diagrams as PIM or PSM.'),
    ('1.1', 'M', _OWNER, '4, 9, 11. Revised ranking and cutoff rules, linked use cases to requirements and documented design pattern choices.'),
    ('1.2', 'A', _OWNER, '9–10, 13. Added design sequences for UC-04 and UC-09, expanded the PSM and evaluated concurrent tasks.'),
    ('1.3', 'M', _OWNER, '3–4, 7.b. Updated final placings under Article 12.6 and added the Viewer and UC-11 View Live Scores.'),
    ('1.3', 'M', _M1, '4, 7.b. Revised UC-01 to UC-03 to cover draft events, entry checks, pairings and scorecard creation.'),
    ('1.3', 'M', _M2, '7.b. Revised UC-04 and UC-05 and their diagrams to cover score entry, score verification and score status.'),
    ('1.3', 'M', _M5, '7.b. Revised UC-09 and UC-10 interaction diagrams to clarify ranking selection and placing information.'),
    ('1.4', 'M', _M1, '4, 7. Revised duplicate checks, substitution deadlines, bye notices and target positions in UC-01 to UC-03.'),
    ('1.4', 'M', _M1, '9, 12. Updated class operations and the event lock to prevent scorecard creation during team substitutions.'),
    ('1.4', 'M', _OWNER, '4, 7, 9. Aligned UC-07 to UC-10 with the design and integrated the UC-01 to UC-03 revisions.'),
    ('1.4', 'M', _OWNER, '4, 7.b. Clarified scorecard submission in UC-04 and how UC-11 reloads the scoreboard after a disconnect.'),
    ('1.4', 'A', _OWNER, '3–4, 7–11. Linked team assignments to report sections and figures to full-size diagrams.'),
    ('1.4', 'M', _OWNER, '5, 6, 12. Renumbered interfaces and quality requirements. Updated the data dictionary and API responses.'),
    ('1.4', 'A', _OWNER, '4, 7, 12. Added Scorer reassignment to UC-03 and its API. The user who entered the scores cannot verify the card.'),
    ('1.4', 'M', _OWNER, '7. Marked repeated messages with * and used {xor} to show that each End has exactly one owner.'),
    ('1.4', 'A', _OWNER, '6, 9–11. Set NFR-03 recovery targets (RTO 30 min, RPO 5 min) and specified off-host backups.'),
    ('1.4', 'M', _OWNER, '8–11. Redrew the architecture to show four clients sharing one service, its interfaces and the deployed artifacts.'),
    ('1.5', 'A', _OWNER, '4, 7, 12. Added Void for unverified cards after a withdrawal, disqualification or match forfeit.'),
    ('1.5', 'M', _OWNER, '7.b, 9. Simplified analysis messages and mapped them to operation signatures in the design.'),
    ('1.6', 'A', _OWNER, 'Appendix A. Added the screen flow, five mockups, six scenarios and links to the Figma components and prototype.'),
    ('1.7', 'M', _OWNER, '3–5, 7–8. Integrated the 11 use cases into one communication view; aligned clients, components, four-tier deployment, recovery, security and performance design; added the RecoveryCheckUI and seven new mockups (twelve in total) covering scenarios A–G.'),
    ('1.7', 'A', _OWNER, '8, Appendix A. Added the resolved/unresolved requirements table (U1–U7), rebuilt the public RDS and corrected the final figure and screen-flow references after the 17/12 lecturer feedback.'),
    ('1.7', 'A', _OWNER, '8. Added the scale assumptions and growth path next to the comparison of architectural styles.'),
    ('1.7', 'M', _OWNER, '3–5, 8. Revised UML notation and layouts, aligned state transitions with messages, and clarified entity ownership and publication through RankingControl.'),
)
VERSION = CHANGES[-1][0]
# The original UC-11 was a different goal. View Live Scores first appears in V1.3.
UC_CREATED = {**{f'UC-{n:02}': '04/12/2026' for n in range(1, 11)}, 'UC-11': '09/12/2026'}

# A class-specific definition takes precedence over a shared term.
DESCRIPTIONS = {
    'Tournament.name': 'Tournament title shown on published results.',
    'venue': 'Location of the tournament.', 'startDate': 'First day.', 'endDate': 'Last day.',
    'division': 'Equipment division used for eligibility and scoring.',
    'Event.gender': 'Category in which the entry competes.',
    'Event.ageClass': 'Competition age class. All entries for an athlete in one tournament must use the same age class.',
    'type': 'Whether the event is individual, team or Mixed Team.',
    'Event.status': 'Whether the event is being configured, open or closed.',
    'substitutionDeadline': 'Article 11.4.5 deadline for written substitution notices, taken from the approved schedule. Required before a Team or Mixed Team event opens; empty for individual events.',
    'Round.kind': 'Qualification Round or Match Play Round.',
    'stage': 'Stage within match play, such as a quarterfinal.',
    'distanceM': 'Shooting distance in metres.', 'endCount': 'Scheduled number of ends.',
    'arrowsPerEnd': 'Number of regular arrows per entry per end.',
    'code': 'Identifying code of the Member Association.', 'MemberAssociation.name': 'Official association name.',
    'athleteNo': 'Number identifying the athlete independently of their name.',
    'Athlete.name': 'Competitor name on the roster.', 'Athlete.gender': 'Registered athlete gender.',
    'entryNo': 'Registration number within the event.', 'Entry.status': 'Current participation or eligibility.',
    'statusNote': 'Required reason for a withdrawal or disqualification. Empty for an active entry.',
    'matchNo': 'Number on the supplied match pairing.',
    'Match.status': 'Progress of scoring and finalization, or a recorded bye.',
    'outcome': 'How the winning entry was determined; absent before resolution.',
    'byeNotice': 'Reference to the committee notice or match chart that awards an official bye; required for a Bye, absent otherwise.',
    'reviewRequired': 'A correction flagged this finalized match for review. The winner and outcome stand. The flag does not block publication.',
    'cardNo': 'Number identifying the scorecard and its paper evidence.',
    'targetButt': 'Assigned target butt number.', 'position': 'Assigned shooting position at that butt.',
    'detail': 'Shooting detail (AB or CD) in which the position shoots. Positions A and B shoot in AB; C and D shoot in CD.',
    'cardPair': 'Which two records the judge reconciles; ElectronicAndPaper when issued, TwoPaper if UC-04 falls back to paper.',
    'Scorecard.status': 'Entry and verification stage. Void is permanent.',
    'revision': 'Monotonic revision of the scorecard, checked against expectedVersion on writes and used for recovery reconciliation.',
    'voidReason': 'Required only for Void cards. Records the withdrawal, disqualification or match forfeit that closed the card.',
    'writtenTotal': 'Total written on paper; an empty field is distinct from zero.',
    'written10s': 'Number of 10s written on paper.', 'writtenXs': 'Number of Xs written on paper.',
    'written9s': 'Number of 9s written on paper where the distance requires it.',
    'athleteSigned': 'Whether the athlete signed the paper card.', 'scorerSigned': 'Whether the scorer signed it.',
    '/total': 'Points calculated from the card’s played ends, subject to reconciliation.',
    '/tens': 'Credited 10s, including Xs.', '/xs': 'Credited inner 10s.', '/nines': 'Credited 9s.',
    'endNo': 'End number on the card.', 'End.kind': 'Distinguishes a regular end from a shoot-off.',
    '/endTotal': 'Sum of credited arrow values in this end.', '/setPoints': 'Points earned when an end is scored as a set.',
    'seq': 'Arrow position within the end.', 'value': 'Recorded arrow value; a blank is not a miss.',
    'forfeited': 'The judge initialled the loss of this arrow’s score; retain its value but count a miss.',
    'judgeInitials': 'Initials of the Judge who confirmed the forfeiture. Required for a forfeited arrow; otherwise absent.',
    'closestRank': 'Order of proximity to the centre when a shoot-off requires a distance comparison.',
    'Correction.reason': 'Grounds for changing a verified arrow value.',
    'Correction.oldValue': 'The value before the correction.', 'Correction.newValue': 'The approved replacement.',
    'Correction.correctedAt': 'When the judge approved the correction.',
    'Ranking.kind': 'Qualification ranking or final ranking for the event.',
    'Ranking.status': 'Qualification versions may be Provisional or Official. Final versions are saved only as Official at publication.',
    'Ranking.version': 'Version number within the event and ranking kind.',
    'Ranking.publishedAt': 'Release time; empty only for an unpublished qualification version.',
    '/cutoffResolved': 'True when no equal-total group crosses an elimination cutoff without a recorded shoot-off order.',
    'RankingEntry.rank': 'Place in this version; absent for a status-only entry.',
    'RankingEntry.total': 'Points credited in this ranking when applicable.',
    'RankingEntry.tens': 'Credited 10s including Xs.', 'RankingEntry.xs': 'Credited inner 10s.',
    'RankingEntry.nines': 'Credited 9s where the tie order uses them.',
    'RankingEntry.status': 'Reason for listing the entry without a place.',
    'User.name': 'Operator’s display name.', 'User.role': 'Application role assigned to the operator.',
}

# One-line entity descriptions for the data dictionary when docs/04 has no domain-class row.
ENTITY_NOTES = {
    'Tournament': 'Tournament heading, venue and dates.',
    'Event': 'The competition for one division, gender, age class and event type.',
    'Round': 'The shooting format and distance for one part of an event.',
    'MemberAssociation': 'The association that registers an athlete.',
    'Athlete': 'A competitor on the approved roster.',
    'Entry': 'An individual or team registered in one event.',
    'Match': 'A match pairing, its outcome and its winner.',
    'Scorecard': 'The numbered scoring record for one entry in one round.',
    'End': 'A group of arrows shot together, scored as a set where applicable.',
    'Arrow': 'One arrow position, its recorded value and any loss of score or proximity order.',
    'Correction': 'A judge-approved change to a verified arrow value.',
    'Ranking': 'A numbered ranking for one event. On Final versions, source_ranking_id references the Qualification version used to compile it; otherwise it is null.',
    'RankingEntry': 'One entry’s place, credited figures or status in a ranking version.',
    'User': 'A named operator authorized to use the system.',
}
