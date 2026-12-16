"""Verified OPSC ASO Paper III (English & Odia Language) seed shard.

Covers all 17 Paper III syllabus topics (8 English + 9 Odia) with:
- 94 flashcards (45 English + 49 Odia, >= 5 cards per topic)
- 200 PYQs (100 English + 100 Odia) enabling a full-length 200-question Paper III mock.

All Odia content adheres to BSE Odisha Class IX-X Madhyamika Byakarana standards.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

SOURCE_NOTE = "OPSC ASO Exam-Pattern Practice Question (Verified Answer Key)"
YEARS = (2019, 2021, 2022, 2023, 2024)

ENGLISH_TOPICS = (
    "p3-eng-sva",
    "p3-eng-tenses",
    "p3-eng-vpa",
    "p3-eng-art",
    "p3-eng-err",
    "p3-eng-rearr",
    "p3-eng-vocab",
    "p3-eng-rc",
)

ODIA_TOPICS = (
    "p3-odia-kriya",
    "p3-odia-kala",
    "p3-odia-kriyabis",
    "p3-odia-sva",
    "p3-odia-err",
    "p3-odia-syn",
    "p3-odia-ant",
    "p3-odia-rearr",
    "p3-odia-rc",
)

ALL_TOPICS = ENGLISH_TOPICS + ODIA_TOPICS


def _basic(
    topic_id: str,
    front: str,
    back: str,
    explanation: str,
    tags: list[str],
    mnemonic_note: str | None = None,
) -> dict[str, Any]:
    item: dict[str, Any] = {
        "topic_id": topic_id,
        "card_type": "basic",
        "front": front,
        "back": back,
        "explanation": explanation,
        "is_current_affairs": False,
        "tags": tags,
    }
    if mnemonic_note:
        item["mnemonic_note"] = mnemonic_note
    return item


def _cloze(
    topic_id: str,
    front: str,
    back: str,
    explanation: str,
    tags: list[str],
    mnemonic_note: str | None = None,
) -> dict[str, Any]:
    item: dict[str, Any] = {
        "topic_id": topic_id,
        "card_type": "cloze",
        "front": front,
        "back": back,
        "explanation": explanation,
        "is_current_affairs": False,
        "tags": tags,
    }
    if mnemonic_note:
        item["mnemonic_note"] = mnemonic_note
    return item


def _mcq(
    topic_id: str,
    front: str,
    options: list[str],
    correct_option_index: int,
    explanation: str,
    tags: list[str],
    mnemonic_note: str | None = None,
) -> dict[str, Any]:
    item: dict[str, Any] = {
        "topic_id": topic_id,
        "card_type": "mcq",
        "front": front,
        "back": options[correct_option_index],
        "options": options,
        "correct_option_index": correct_option_index,
        "explanation": explanation,
        "is_current_affairs": False,
        "tags": tags,
    }
    if mnemonic_note:
        item["mnemonic_note"] = mnemonic_note
    return item


def _pyq(
    topic_id: str,
    subject: str,
    question_text: str,
    options: list[str],
    correct_option_index: int,
    explanation: str,
    year: int,
) -> dict[str, Any]:
    return {
        "year": year,
        "paper_code": "paper_3",
        "subject": subject,
        "topic_id": topic_id,
        "question_text": question_text,
        "options": options,
        "correct_option_index": correct_option_index,
        "explanation": explanation,
        "source_note": SOURCE_NOTE,
    }


# ============================================================================
# SECTION A: ENGLISH LANGUAGE FLASHCARDS (45 cards across 8 topics)
# ============================================================================

_ENGLISH_CARDS: list[dict[str, Any]] = [
    # --- 1. p3-eng-sva (6 cards) ---
    _basic(
        "p3-eng-sva",
        "How does the verb agree when two subjects are joined by 'as well as', 'along with', 'together with', or 'accompanied by'?",
        "The verb always agrees with the FIRST subject, ignoring the parenthetical phrase.",
        "Phrases such as 'as well as', 'with', 'along with', 'together with', and 'besides' do not form compound plural subjects; e.g., 'The Minister, along with his secretaries, HAS arrived.'",
        ["english", "sva", "grammar"],
        mnemonic_note="With 'as well as / along with', look LEFT to the first subject.",
    ),
    _cloze(
        "p3-eng-sva",
        "'A number of candidates {{c1::have::has/have}} applied,' whereas 'The number of candidates {{c2::has::has/have}} risen this year.'",
        "have; has",
        "'A number of + plural noun' means 'many' and takes a plural verb. 'The number of + plural noun' refers to a single numerical figure and takes a singular verb.",
        ["english", "sva", "grammar"],
        mnemonic_note="A number = Many (Plural); The number = Count (Singular).",
    ),
    _basic(
        "p3-eng-sva",
        "When does a collective noun (jury, committee, team, audience) take a singular verb versus a plural verb?",
        "SINGULAR when the group acts as one unified body; PLURAL when its individual members act separately or disagree.",
        "Example: 'The jury HAS reached its unanimous verdict' (one unit) vs 'The jury WERE divided in their opinions' (individual members; note the plural pronoun 'their').",
        ["english", "sva", "collective-nouns"],
    ),
    _cloze(
        "p3-eng-sva",
        "In the emphatic structure 'Many a + singular noun', the verb is always singular: 'Many a student {{c1::has::has/have}} struggled with this rule.'",
        "has",
        "Although 'many a' conveys a plural idea, it is followed by a singular countable noun and requires a singular verb and singular pronoun ('his/her'). Contrast with 'Many students HAVE struggled.'",
        ["english", "sva", "grammar"],
    ),
    _basic(
        "p3-eng-sva",
        "Which nouns end in '-s' yet take a SINGULAR verb in standard exam grammar?",
        "Subjects of study (Physics, Mathematics, Economics), diseases (Measles, Mumps, Rickets), games (Billiards, Darts), and nouns like News, Innings, and Summons.",
        "Example: 'No news IS good news' and 'Physics IS my favourite subject.' Exception: when preceded by a possessive ('His mathematics ARE weak' = calculations), a plural verb is used.",
        ["english", "sva", "nouns"],
    ),
    _mcq(
        "p3-eng-sva",
        "Choose the grammatically correct verb: 'Slow and steady ___ the race, whereas the poet and the philosopher ___ arrived.'",
        ["wins; have", "win; has", "wins; has", "win; have"],
        0,
        "'Slow and steady' expresses a single unified idea (singular -> 'wins'). Repeating the article 'the' before both 'poet' and 'philosopher' indicates two distinct people (plural -> 'have').",
        ["english", "sva", "compound-subject"],
    ),

    # --- 2. p3-eng-tenses (6 cards) ---
    _basic(
        "p3-eng-tenses",
        "When two actions happen sequentially in the past, which tense is used for the EARLIER action and which for the LATER action?",
        "Past Perfect (had + V3) for the earlier action; Past Simple (V2) for the later action.",
        "Example: 'The patient HAD DIED before the doctor ARRIVED.' Using Past Perfect for both clauses or using Simple Past when sequence is emphasized with 'before/after' is a frequent exam trap.",
        ["english", "tenses", "past-perfect"],
        mnemonic_note="Earlier Past = had + V3; Later Past = V2.",
    ),
    _basic(
        "p3-eng-tenses",
        "Summarize the verb structures of the four standard English Conditional sentences (Types 0, 1, 2, and 3).",
        "Type 0: If + V1, V1 (facts) | Type 1: If + V1, will + V1 (likely) | Type 2: If + V2/were, would + V1 (hypothetical) | Type 3: If + had + V3, would have + V3 (unreal past).",
        "Never place 'will' or 'would' inside the 'if'-clause in standard conditionals. For unreal present wishes with 'be', use 'were' for all subjects ('If I were you, I would accept').",
        ["english", "tenses", "conditionals"],
        mnemonic_note="V1->will+V1 | V2->would+V1 | had+V3->would have+V3.",
    ),
    _cloze(
        "p3-eng-tenses",
        "After 'It is time', 'It is high time', or 'It is about time' followed by a subject, always use the Past Simple (V2): 'It is high time you {{c1::started::start/started}} revising seriously.'",
        "started",
        "When a subject follows 'It is high time', English uses the unreal past (V2) to signal overdue urgency. Without a subject, use an infinitive: 'It is time TO START.'",
        ["english", "tenses", "subjunctive"],
    ),
    _cloze(
        "p3-eng-tenses",
        "With past-time inversion, 'No sooner {{c1::had::had/did}} he entered the room {{c2::than::than/when}} the telephone rang' and 'Hardly had he left {{c3::when::when/than}} it began to rain.'",
        "had; than; when",
        "Correlative pairing rule: 'No sooner' ALWAYS pairs with 'than', whereas 'Hardly' and 'Scarcely' ALWAYS pair with 'when' (or 'before'). Both trigger subject-auxiliary inversion at sentence start.",
        ["english", "tenses", "inversion"],
        mnemonic_note="No sooner -> THAN; Hardly/Scarcely -> WHEN.",
    ),
    _mcq(
        "p3-eng-tenses",
        "Which tense is required with future deadline markers such as 'by next year', 'by 2030', or 'by the time you arrive'?",
        ["Future Continuous (will be + V-ing)", "Future Perfect (will have + V3)", "Present Continuous (is/are + V-ing)", "Simple Past (V2)"],
        1,
        "Time expressions beginning with 'by + future point of time' indicate an action completed before that deadline, requiring Future Perfect ('By next June, she will have graduated').",
        ["english", "tenses", "future-perfect"],
    ),
    _basic(
        "p3-eng-tenses",
        "What are stative verbs, and what tense restriction applies to them in competitive English exams?",
        "Stative verbs express states of being, possession, thought, or emotion (know, own, belong, believe, love, seem, understand) and normally DO NOT take continuous (-ing) tenses.",
        "Say 'I KNOW the answer' (not 'I am knowing') and 'This book BELONGS to me' (not 'is belonging'). Use Present Perfect ('I have known him for ten years') instead of Present Perfect Continuous.",
        ["english", "tenses", "stative-verbs"],
    ),

    # --- 3. p3-eng-vpa (6 cards) ---
    _basic(
        "p3-eng-vpa",
        "Recall six high-frequency fixed verb/adjective + preposition collocations frequently tested in OPSC ASO English.",
        "abide BY (rules), accused OF (a crime), acquainted WITH (a person/subject), addicted TO (a habit), comply WITH (orders), insist ON (doing something).",
        "Fixed prepositions cannot be guessed by literal translation from Odia or Hindi. Also memorize: prevent FROM, abstain FROM, fond OF, devoid OF, and eligible FOR.",
        ["english", "prepositions", "collocations"],
    ),
    _basic(
        "p3-eng-vpa",
        "Distinguish the preposition usage for 'agree' and 'angry' when referring to a PERSON versus a THING/PROPOSAL.",
        "Agree WITH a person, agree TO a proposal/plan, agree ON a point/date. Angry WITH a person, angry AT a thing/behaviour.",
        "Example: 'I agree WITH my colleague, though I cannot agree TO his final demand.' Similarly, 'The officer was angry WITH the clerk AT his careless mistake.'",
        ["english", "prepositions", "grammar"],
        mnemonic_note="WITH = person; TO = proposal; AT = thing/behaviour.",
    ),
    _cloze(
        "p3-eng-vpa",
        "Latin comparatives ending in '-ior' (senior, junior, superior, inferior, prior) and the verb 'prefer' always take {{c1::to::than/to}}, never 'than': 'She is junior {{c2::to::than/to}} him.'",
        "to; to",
        "Never write 'senior than' or 'prefer tea than coffee'. Use 'to' for two nouns/gerunds ('prefer reading to watching TV'), and 'rather than' only between two infinitives ('prefer to walk rather than ride').",
        ["english", "prepositions", "comparatives"],
    ),
    _basic(
        "p3-eng-vpa",
        "State the exact preposition difference between 'die of', 'die from', 'die in', and 'die for'.",
        "die OF a disease/hunger/thirst; die FROM an external cause (wound, overwork, snakebite); die IN an accident/battle; die FOR a noble cause/country.",
        "Example: 'He died OF malaria' vs 'He died FROM excessive exhaustion' vs 'The freedom fighter died FOR his motherland.' This distinction is an OPSC grammar staple.",
        ["english", "prepositions", "verbs"],
    ),
    _mcq(
        "p3-eng-vpa",
        "Which verb form must follow prepositional phrases such as 'look forward to', 'accustomed to', 'with a view to', and 'be used to'?",
        ["Base infinitive (V1)", "Gerund (V-ing)", "Past participle (V3)", "Simple past (V2)"],
        1,
        "In these expressions, 'to' is a PREPOSITION rather than an infinitive marker, so it must be followed by a noun or gerund (V-ing): 'I look forward to HEARING from you.'",
        ["english", "verbs", "gerund"],
        mnemonic_note="Look forward to + V-ing (here 'to' is a preposition!).",
    ),
    _cloze(
        "p3-eng-vpa",
        "When a negative adverb ('Hardly', 'Seldom', 'Never', 'Rarely') begins a sentence, apply subject-auxiliary inversion: 'Seldom {{c1::have we seen::we have seen / have we seen}} such discipline.'",
        "have we seen",
        "Placing a negative or restrictive adverb at the front of a clause reverses normal subject-verb order into question order (Auxiliary + Subject + Main Verb) without turning the sentence into a question.",
        ["english", "adverbs", "inversion"],
    ),

    # --- 4. p3-eng-art (5 cards) ---
    _basic(
        "p3-eng-art",
        "What is the golden rule governing the choice between indefinite articles 'a' and 'an'?",
        "Choice depends strictly on the INITIAL SPOKEN SOUND (phoneme), not the initial written letter: 'an' before vowel sounds, 'a' before consonant sounds.",
        "Silent 'h' and vowel-sounding abbreviations take 'an' (an honest man, an hour, an heir, an FIR, an MLA, an SDO). Consonant 'y' or 'w' sounds take 'a' (a European, a university, a uniform, a one-rupee note).",
        ["english", "articles", "phonetics"],
        mnemonic_note="Sound rules spelling: 'a YOU-niversity', 'a WUN-rupee', 'an EFF-I-R'.",
    ),
    _basic(
        "p3-eng-art",
        "List the major geographical and institutional categories that always require the definite article 'the'.",
        "Rivers (the Mahanadi), oceans/seas (the Bay of Bengal), mountain ranges (the Himalayas), deserts (the Thar), island groups (the Andamans), holy books, newspapers, superlatives, and unique objects (the sun).",
        "Contrast: individual mountain peaks (Mount Everest, Deomali) and single lakes (Chilika Lake) do NOT take 'the', whereas mountain ranges (the Eastern Ghats) and rivers (the Brahmani) DO take 'the'.",
        ["english", "articles", "geography"],
    ),
    _cloze(
        "p3-eng-art",
        "Zero Article Rule: Omit articles before general names of {{c1::languages::category}} (Odia, English), {{c2::meals::category}} (breakfast, dinner), games (hockey), and abstract nouns used in a general sense (honesty).",
        "languages; meals",
        "Say 'She speaks Odia fluently' and 'Honesty is the best policy' without 'the'. Add 'the' only when particularized: 'THE honesty of the officer won praise' or 'THE dinner we had last night.'",
        ["english", "articles", "zero-article"],
    ),
    _cloze(
        "p3-eng-art",
        "Double Comparative Rule: Use 'the' before both comparative adjectives/adverbs in parallel clauses: '{{c1::The::Article}} harder you work, {{c2::the::Article}} better your score will be.'",
        "The; the",
        "In proportional cause-and-effect comparisons, both clauses begin with 'the + comparative'. Similarly, 'the + adjective' denotes a whole class with a plural verb ('The poor NEED support').",
        ["english", "articles", "comparatives"],
    ),
    _mcq(
        "p3-eng-art",
        "Choose the correct pair of articles: '___ European scholar wrote ___ authentic history of Kalinga.'",
        ["An; an", "A; an", "A; a", "The; a"],
        1,
        "'European' begins with the consonant sound /ju:/ ('yoo'), so it takes 'A'. 'Authentic' begins with the vowel sound /ɔ:/, so it takes 'an'.",
        ["english", "articles", "mcq"],
    ),

    # --- 5. p3-eng-err (6 cards) ---
    _basic(
        "p3-eng-err",
        "Identify six common redundancy (superfluous expression) errors frequently tested in Error Spotting.",
        "return back -> return | repeat again -> repeat | cousin brother/sister -> cousin | revert back -> revert | final conclusion -> conclusion | enter into (a room) -> enter.",
        "Each erroneous phrase repeats a meaning already built into the head word ('return' already means 'go/come back'; 'cousin' needs no gender noun). Eliminate the redundant word.",
        ["english", "error-correction", "redundancy"],
    ),
    _cloze(
        "p3-eng-err",
        "Preposition Trap Corrections: Never write 'despite of' — use '{{c1::despite::1 word}}' or 'in spite of'. Never write 'discuss about' — simply write '{{c2::discuss::1 word}} + topic'.",
        "despite; discuss",
        "Transitive verbs like discuss, describe, order, emphasise, investigate, and comprise (in active voice) take direct objects without extra prepositions ('The committee discussed the budget', 'The book comprises ten chapters').",
        ["english", "error-correction", "prepositions"],
    ),
    _basic(
        "p3-eng-err",
        "State the two classic conjunction errors involving 'although/though' and 'unless/until'.",
        "1. Never follow 'although/though' with 'but' (use a comma or 'yet'). 2. Never put 'not' in the clause introduced by 'unless' or 'until' because both are already negative.",
        "Wrong: 'Although he is rich, but he is unhappy' -> Correct: 'Although he is rich, he is unhappy.' Wrong: 'Unless you do not work' -> Correct: 'Unless you work.'",
        ["english", "error-correction", "conjunctions"],
    ),
    _cloze(
        "p3-eng-err",
        "Pronoun Case after Prepositions: Always use the objective case after 'between', 'except', 'let', and 'but': 'Keep this secret strictly between you and {{c1::me::I/me}}.'",
        "me",
        "'Between' is a preposition, so every pronoun acting as its object must be in objective case (me, him, her, us, them). Saying 'between you and I' is hypercorrection and grammatically wrong.",
        ["english", "error-correction", "pronouns"],
    ),
    _mcq(
        "p3-eng-err",
        "Which sentence avoids BOTH double-comparative and countable/uncountable quantifier errors?",
        [
            "There are less candidates this year, making competition more easier.",
            "There are fewer candidates this year, making competition easier.",
            "There are less candidates this year, making competition easier.",
            "There are fewer candidates this year, making competition more easier.",
        ],
        1,
        "Use 'fewer' with countable plural nouns ('candidates') and 'less' with uncountable nouns ('water', 'time'). Never pair 'more' with an '-er' comparative ('more easier' is a double comparative).",
        ["english", "error-correction", "quantifiers"],
    ),
    _basic(
        "p3-eng-err",
        "What modal auxiliary must follow 'lest', and which nouns are uncountable (never pluralized with '-s') in error spotting?",
        "'Lest' is always followed by 'should' (never 'will/may' and never 'not'). Uncountable nouns: scenery, furniture, information, advice, luggage, machinery, poetry, and equipment.",
        "Example: 'Hurry up lest you SHOULD miss the bus.' And 'The SCENERY (not sceneries) of Daringbadi IS (not are) enchanting' / 'He gave me useful ADVICE (not advices).'",
        ["english", "error-correction", "nouns"],
    ),

    # --- 6. p3-eng-rearr (5 cards) ---
    _basic(
        "p3-eng-rearr",
        "List the four fastest cues for solving P-Q-R-S Sentence Rearrangement questions accurately under exam time pressure.",
        "1. Identify the independent opening sentence (introduces a noun/topic, no dangling pronoun). 2. Match Pronoun-Antecedent pairs. 3. Follow General-to-Specific or Chronological order. 4. Verify Mandatory Pairs via connectors.",
        "Once you lock even ONE certain mandatory pair (e.g., Q must immediately precede S), eliminate 2–3 wrong options instantly rather than rebuilding all 24 permutations from scratch.",
        ["english", "rearrangement", "strategy"],
        mnemonic_note="O-P-C-M: Opener, Pronouns, Chronology, Mandatory pairs.",
    ),
    _cloze(
        "p3-eng-rearr",
        "Sentences starting with transition words like '{{c1::However::contrast}}', '{{c2::Therefore::result}}', 'Moreover', or 'Nevertheless' almost never serve as the opening sentence of a standalone paragraph.",
        "However; Therefore",
        "Discourse connectors refer back to a preceding claim: 'However/Yet' signals contrast with the previous sentence, while 'Therefore/Consequently' introduces a conclusion drawn from earlier premises.",
        ["english", "rearrangement", "connectors"],
    ),
    _basic(
        "p3-eng-rearr",
        "How do indefinite ('a/an') and definite ('the') articles create a mandatory sequence in jumbled paragraphs?",
        "A sentence introducing a new person, place, or concept with 'a/an' ALWAYS precedes a sentence referring back to it with 'the' or a demonstrative ('this/that/these').",
        "Example: 'A severe cyclone struck the coast' MUST come before 'The cyclone uprooted thousands of trees.' Similarly, a full name ('Dr. A.P.J. Abdul Kalam') always precedes a surname or pronoun ('Kalam' / 'He').",
        ["english", "rearrangement", "articles"],
    ),
    _basic(
        "p3-eng-rearr",
        "How should you approach single-sentence P-Q-R-S rearrangement (splitting one sentence into four fragments)?",
        "Follow core English clause architecture: Subject phrase -> Finite Verb -> Direct Object/Complement -> Prepositional/Adverbial modifiers, checking preposition-object continuity across fragment boundaries.",
        "If fragment P ends with a preposition ('of', 'with', 'in') or transitive verb ('promotes'), the immediately following fragment MUST begin with a compatible noun phrase or gerund.",
        ["english", "rearrangement", "syntax"],
    ),
    _mcq(
        "p3-eng-rearr",
        "Rearrange into a coherent sentence: (P) across coastal Odisha / (Q) timely evacuation saved / (R) thousands of lives / (S) before the cyclone made landfall.",
        ["Q-R-P-S", "P-Q-S-R", "R-Q-P-S", "S-R-Q-P"],
        0,
        "Subject + Verb (Q: 'timely evacuation saved') -> Direct Object (R: 'thousands of lives') -> Place modifier (P: 'across coastal Odisha') -> Time clause (S: 'before the cyclone made landfall').",
        ["english", "rearrangement", "mcq"],
    ),

    # --- 7. p3-eng-vocab (6 cards) ---
    _basic(
        "p3-eng-vocab",
        "Decode six high-yield Latin/Greek roots used across OPSC English vocabulary questions: mal-, omni-, chron-, phil-, loqu-, and eu-.",
        "mal- = bad (malevolent, malice) | omni- = all (omnipresent, omniscient) | chron- = time (chronic, chronology) | phil- = love (philanthropist) | loqu- = speak (eloquent, loquacious) | eu- = good/well (eulogy, euphemism).",
        "Recognizing prefixes and roots lets you eliminate wrong options even for unfamiliar words. For example, 'loquacious' (loqu- = speak) immediately points to 'talkative'.",
        ["english", "vocabulary", "roots"],
    ),
    _basic(
        "p3-eng-vocab",
        "Memorize five top exam Synonyms: Ephemeral, Pragmatic, Mitigate, Ubiquitous, and Candid.",
        "Ephemeral = short-lived/transient | Pragmatic = practical/realistic | Mitigate = lessen/alleviate | Ubiquitous = omnipresent/everywhere | Candid = frank/outspoken.",
        "These five words appear repeatedly in OPSC, SSC, and state PSC language papers. Pair each with its antonym: Ephemeral↔Perpetual, Pragmatic↔Idealistic, Mitigate↔Aggravate, Ubiquitous↔Rare, Candid↔Deceptive.",
        ["english", "vocabulary", "synonyms"],
    ),
    _basic(
        "p3-eng-vocab",
        "Memorize five top exam Antonym pairs: Altruistic, Verbose, Ambiguous, Obstinate, and Magnanimous.",
        "Altruistic ↔ Selfish | Verbose ↔ Concise/Succinct | Ambiguous ↔ Clear/Explicit | Obstinate ↔ Flexible/Compliant | Magnanimous ↔ Petty/Mean.",
        "Pay special attention to 'Magnanimous' (Latin magna + animus = great-souled/generous in forgiving) vs 'Petty', and 'Verbose' (wordy) vs 'Concise/Laconic'.",
        ["english", "vocabulary", "antonyms"],
    ),
    _cloze(
        "p3-eng-vocab",
        "A {{c1::meticulous::extremely careful}} auditor checks every receipt twice, while a {{c2::resilient::able to recover quickly}} community rebuilds rapidly after a cyclone.",
        "meticulous; resilient",
        "'Meticulous' means showing great attention to detail (antonym: careless/sloppy). 'Resilient' means able to withstand or recover quickly from difficult conditions (antonym: fragile/vulnerable).",
        ["english", "vocabulary", "cloze"],
    ),
    _basic(
        "p3-eng-vocab",
        "Give the exact One-Word Substitutions for: (1) a cure for all ills, (2) one who speaks many languages, (3) one who hates mankind, (4) published after the author's death.",
        "(1) Panacea, (2) Polyglot, (3) Misanthrope, (4) Posthumous.",
        "Also remember: Philanthropist (lover of mankind), Omniscient (all-knowing), Infallible (incapable of making mistakes), and Veteran (person with long experience in a field).",
        ["english", "vocabulary", "one-word"],
    ),
    _mcq(
        "p3-eng-vocab",
        "What does the idiom 'a blessing in disguise' mean?",
        [
            "A hidden danger that causes sudden failure",
            "An apparent misfortune that eventually produces a good outcome",
            "A formal reward given anonymously",
            "A dishonest person pretending to be generous",
        ],
        1,
        "'A blessing in disguise' refers to something that initially seems bad or unlucky but turns out to be beneficial later. Other exam staples: 'bite the bullet' (endure hardship bravely), 'break the ice' (initiate friendly conversation).",
        ["english", "vocabulary", "idioms"],
    ),

    # --- 8. p3-eng-rc (5 cards) ---
    _basic(
        "p3-eng-rc",
        "What are the five standard Reading Comprehension question types in OPSC ASO English, and what is the fastest solving order?",
        "1. Specific Fact/Detail, 2. Contextual Vocabulary, 3. Main Idea/Title, 4. Inference, 5. Author's Tone. Solve Specific Fact and Vocabulary first while scanning, then answer Main Idea, Inference, and Tone.",
        "Skimming the questions for 15 seconds before reading the passage tells you exactly which facts and words to watch for, saving 30–40% reading time without sacrificing accuracy.",
        ["english", "rc", "strategy"],
    ),
    _basic(
        "p3-eng-rc",
        "Distinguish five common Author's Tone descriptors tested in Reading Comprehension: Objective/Analytical, Cautionary, Laudatory, Skeptical, and Critical.",
        "Objective/Analytical = neutral and evidence-based | Cautionary = warning of risks | Laudatory = praising | Skeptical = expressing doubt | Critical = pointing out flaws.",
        "Match tone to the author's adjectives and modal verbs: data-driven prose without strong emotion is 'analytical/informative', whereas warnings like 'must guard against' signal a 'cautionary' tone.",
        ["english", "rc", "tone"],
    ),
    _cloze(
        "p3-eng-rc",
        "In RC Inference questions, a valid inference must be {{c1::strictly supported::relationship}} by the passage; beware of distractor options containing extreme qualifiers like '{{c2::always::qualifier}}', 'never', or 'only'.",
        "strictly supported; always",
        "An inference is a logical deduction directly grounded in the author's statements—never outside general knowledge. Extreme options overgeneralize beyond what the passage proves.",
        ["english", "rc", "inference"],
    ),
    _cloze(
        "p3-eng-rc",
        "When answering Contextual Vocabulary questions in RC, substitute each option back into the sentence to test {{c1::contextual fit::criterion}} rather than picking the word's most common dictionary sense blindly.",
        "contextual fit",
        "Many English words have multiple senses (e.g., 'check' can mean restrain/halt, inspect, or a pattern). Always confirm which meaning preserves the author's logic in that specific sentence.",
        ["english", "rc", "vocabulary"],
    ),
    _mcq(
        "p3-eng-rc",
        "Read: 'While rooftop solar installations have fallen dramatically in cost over the past decade, grid integration remains a bottleneck because afternoon generation peaks rarely match evening household demand. Affordable battery storage is therefore essential to unlock solar energy's full potential.' What is the main idea?",
        [
            "Rooftop solar panels are too expensive for households to adopt.",
            "Energy storage is crucial to overcome the timing mismatch between solar generation and household demand.",
            "Evening electricity consumption should be banned to stabilize the power grid.",
            "Grid operators no longer face any technical challenges with renewable energy.",
        ],
        1,
        "The passage notes solar costs have fallen (eliminating A) and identifies a generation-vs-demand timing mismatch (eliminating D), concluding that affordable battery storage is essential (option B).",
        ["english", "rc", "main-idea"],
    ),
]


# ============================================================================
# SECTION B: ODIA LANGUAGE FLASHCARDS (49 cards across 9 topics)
# ============================================================================

_ODIA_CARDS: list[dict[str, Any]] = [
    # --- 9. p3-odia-kriya (5 cards) ---
    _basic(
        "p3-odia-kriya",
        "ଓଡ଼ିଆ ବ୍ୟାକରଣରେ ସମାପିକା କ୍ରିୟା (Finite Verb) ଓ ଅସମାପିକା କ୍ରିୟା (Non-finite Verb) ମଧ୍ୟରେ ପାର୍ଥକ୍ୟ କ'ଣ?",
        "ସମାପିକା କ୍ରିୟା ବାକ୍ୟର ଭାବକୁ ସମ୍ପୂର୍ଣ୍ଣ କରେ (ଯଥା: 'ଗଲା', 'ପଢ଼ୁଛି'); ଅସମାପିକା କ୍ରିୟା ବାକ୍ୟର ଭାବ ସମ୍ପୂର୍ଣ୍ଣ ନ କରି ଅନ୍ୟ ସମାପିକା କ୍ରିୟା ଉପରେ ନିର୍ଭର କରେ (ଯଥା: 'ଖାଇ', 'ପଢ଼ିଲେ', 'ଯିବାକୁ')।",
        "ଉଦାହରଣ: 'ସେ ଭାତ ଖାଇ ବିଦ୍ୟାଳୟକୁ ଗଲା' — ଏଠାରେ 'ଖାଇ' ହେଉଛି ଅସମାପିକା କ୍ରିୟା ଏବଂ 'ଗଲା' ହେଉଛି ସମାପିକା କ୍ରିୟା। ଅସମାପିକା କ୍ରିୟା ସାଧାରଣତଃ '-ଇ', '-ଇଲେ', '-ଇବାକୁ', '-ଉ' ପ୍ରତ୍ୟୟଯୁକ୍ତ ହୁଏ।",
        ["odia", "kriya", "grammar"],
    ),
    _basic(
        "p3-odia-kriya",
        "ସକର୍ମକ, ଅକର୍ମକ ଓ ଦ୍ୱିକର୍ମକ କ୍ରିୟାକୁ ଗୋଟିଏ ଲେଖାଏଁ ଉଦାହରଣ ସହିତ ବୁଝାଅ।",
        "ସକର୍ମକ (କର୍ମ ଥାଏ): 'ରାମ ବହି ପଢ଼ୁଛି'। ଅକର୍ମକ (କର୍ମ ନ ଥାଏ): 'ଶିଶୁଟି ଶୋଇଛି'। ଦ୍ୱିକର୍ମକ (ଦୁଇଟି କର୍ମ — ଗୌଣ ଓ ମୁଖ୍ୟ): 'ଶିକ୍ଷକ ଛାତ୍ରକୁ ବ୍ୟାକରଣ ପଢ଼ାଉଛନ୍ତି'।",
        "କ୍ରିୟାକୁ 'କ'ଣ' ବା 'କାହାକୁ' ପ୍ରଶ୍ନ କଲେ ଉତ୍ତର ମିଳିଲେ ସକର୍ମକ କ୍ରିୟା ହୁଏ। ଦ୍ୱିକର୍ମକ କ୍ରିୟାରେ ପ୍ରାଣୀବାଚକ କର୍ମ ('ଛାତ୍ରକୁ') ଗୌଣ କର୍ମ ଓ ଅପ୍ରାଣୀବାଚକ କର୍ମ ('ବ୍ୟାକରଣ') ମୁଖ୍ୟ କର୍ମ ଅଟେ।",
        ["odia", "kriya", "sakarmaka"],
    ),
    _cloze(
        "p3-odia-kriya",
        "କର୍ତ୍ତା ନିଜେ କାର୍ଯ୍ୟ ନ କରି ଅନ୍ୟ ଦ୍ୱାରା କରାଉଥିଲେ ତାହାକୁ {{c1::ପ୍ରଯୋଜକ କ୍ରିୟା::କ୍ରିୟାର ପ୍ରକାର}} କହନ୍ତି (ଯଥା: 'ମାଆ ଶିଶୁକୁ କ୍ଷୀର ପିଆଉଛନ୍ତି')।",
        "ପ୍ରଯୋଜକ କ୍ରିୟା",
        "ପ୍ରଯୋଜକ ବା ପ୍ରେରଣାର୍ଥକ କ୍ରିୟାରେ ଦୁଇଜଣ କର୍ତ୍ତା ଥାଆନ୍ତି — ପ୍ରଯୋଜକ କର୍ତ୍ତା ('ମାଆ') ଓ ପ୍ରଯୋଜ୍ୟ କର୍ତ୍ତା ('ଶିଶୁ')। 'ଖୁଆଇବା', 'ପଢ଼ାଇବା', 'ଗଢ଼ାଇବା' ଏହାର ପ୍ରମୁଖ ଉଦାହରଣ।",
        ["odia", "kriya", "prayojaka"],
    ),
    _basic(
        "p3-odia-kriya",
        "ନାମଧାତୁ କ୍ରିୟା (Denominative Verb) କାହାକୁ କହନ୍ତି? ତିନୋଟି ଓଡ଼ିଆ ଉଦାହରଣ ଦିଅ।",
        "ବିଶେଷ୍ୟ ବା ବିଶେଷଣ ପଦରେ ପ୍ରତ୍ୟୟ ଯୋଗ ହୋଇ ଯେଉଁ ଧାତୁ ଓ କ୍ରିୟା ଗଠିତ ହୁଏ, ତାହାକୁ ନାମଧାତୁ କ୍ରିୟା କହନ୍ତି। ଉଦାହରଣ: ହାତ → ହାତେଇବା, ଆଗ → ଆଗେଇବା, ଲାଜ → ଲାଜେଇବା।",
        "ସାଧାରଣ କ୍ରିୟା ମୌଳିକ ଧାତୁରୁ ('ପଢ଼୍', 'ଖା', 'ଯା') ଗଠିତ ହେଉଥିବାବେଳେ ନାମଧାତୁ କ୍ରିୟା ନାମପଦରୁ ('ହାତ', 'ଆଗ', 'ଲାଜ', 'ରଙ୍ଗ') ସୃଷ୍ଟି ହୁଏ।",
        ["odia", "kriya", "namadhatu"],
    ),
    _mcq(
        "p3-odia-kriya",
        "'ସେ ପ୍ରତିଦିନ ସକାଳେ ସ୍ନାନ କରନ୍ତି' — ଏଠାରେ 'ସ୍ନାନ କରନ୍ତି' କେଉଁ ପ୍ରକାରର କ୍ରିୟା?",
        ["ଅମିଶ୍ର କ୍ରିୟା", "ମିଶ୍ର କ୍ରିୟା", "ନାମଧାତୁ କ୍ରିୟା", "ଅସମାପିକା କ୍ରିୟା"],
        1,
        "ବିଶେଷ୍ୟ ବା ବିଶେଷଣ ପଦ ('ସ୍ନାନ', 'ଭୋଜନ', 'ଅପେକ୍ଷା', 'ପସନ୍ଦ') ସହିତ କ୍ରିୟାପଦ ('କରିବା', 'ହେବା') ମିଶି ଗୋଟିଏ କ୍ରିୟାର ଅର୍ଥ ପ୍ରକାଶ କଲେ ତାହା ମିଶ୍ର କ୍ରିୟା ହୁଏ।",
        ["odia", "kriya", "mishra"],
    ),

    # --- 10. p3-odia-kala (5 cards) ---
    _basic(
        "p3-odia-kala",
        "ବର୍ତ୍ତମାନ କାଳର ତିନୋଟି ମୁଖ୍ୟ ଉପବିଭାଗ କ'ଣ କ'ଣ? ପ୍ରତ୍ୟେକର ଗୋଟିଏ ଉଦାହରଣ ଦିଅ।",
        "୧. ସାଧାରଣ ବର୍ତ୍ତମାନ: 'ସୂର୍ଯ୍ୟ ପୂର୍ବରେ ଉଦୟ ହୁଏ' | ୨. ଅସମ୍ପନ୍ନ ବର୍ତ୍ତମାନ: 'ପିଲାମାନେ ଖେଳୁଛନ୍ତି' | ୩. ସମ୍ପନ୍ନ ବର୍ତ୍ତମାନ: 'ସେ ଏବେ ଘରୁ ଆସିଛି'।",
        "ନିତ୍ୟପ୍ରବୃତ୍ତ ବା ସାଧାରଣ କ୍ରିୟା ସାଧାରଣ ବର୍ତ୍ତମାନ, ବର୍ତ୍ତମାନ ଚାଲୁଥିବା କ୍ରିୟା ଅସମ୍ପନ୍ନ ବର୍ତ୍ତମାନ (Present Continuous), ଏବଂ ଏବେ ଶେଷ ହୋଇ ଫଳ ରହିଥିବା କ୍ରିୟା ସମ୍ପନ୍ନ ବର୍ତ୍ତମାନ (Present Perfect) ଅଟେ।",
        ["odia", "kala", "present-tense"],
    ),
    _basic(
        "p3-odia-kala",
        "ଅତୀତ କାଳର ମୁଖ୍ୟ ପ୍ରକାରଗୁଡ଼ିକୁ ଚିହ୍ନିବାର ସହଜ ସୂତ୍ର ଓ ଉଦାହରଣ ଲେଖ।",
        "ସାଧାରଣ ଅତୀତ: 'ଗଲା / ପଢ଼ିଲା' | ଅସମ୍ପନ୍ନ ଅତୀତ: 'ଯାଉଥିଲା / ପଢ଼ୁଥିଲା' | ସମ୍ପନ୍ନ ଅତୀତ: 'ଯାଇଥିଲା / ପଢ଼ିଥିଲା' | ନିତ୍ୟପ୍ରବୃତ୍ତ ଅତୀତ: 'ପିଲାଦିନେ ଆମେ ନଈରେ ଗାଧୋଉଥିଲୁ'।",
        "ଅତୀତ କାଳର କ୍ରିୟାପଦରେ '-ଇଲା / -ଇଲି / -ଇଲେ' ସାଧାରଣ ଅତୀତ, '-ଉଥିଲା' ଅସମ୍ପନ୍ନ ଅତୀତ, ଏବଂ '-ଇଥିଲା' ସମ୍ପନ୍ନ (ପୁରାଘଟିତ) ଅତୀତ ସୂଚାଏ।",
        ["odia", "kala", "past-tense"],
        mnemonic_note="ସାଧାରଣ: -ଇଲା | ଅସମ୍ପନ୍ନ: -ଉଥିଲା | ସମ୍ପନ୍ନ: -ଇଥିଲା।",
    ),
    _cloze(
        "p3-odia-kala",
        "ଭବିଷ୍ୟତରେ କୌଣସି ନିର୍ଦ୍ଦିଷ୍ଟ ସମୟ ସୁଦ୍ଧା କାର୍ଯ୍ୟ ସମାପ୍ତ ହୋଇସାରିଥିବ ବୁଝାଇଲେ {{c1::ସମ୍ପନ୍ନ ଭବିଷ୍ୟତ::କାଳର ନାମ}} କାଳ ହୁଏ (ଯଥା: 'ସନ୍ଧ୍ୟା ସୁଦ୍ଧା ସେ କାମଟି ସାରିଥିବ')।",
        "ସମ୍ପନ୍ନ ଭବିଷ୍ୟତ",
        "ଭବିଷ୍ୟତ କାଳରେ '-ଇବ' ସାଧାରଣ ଭବିଷ୍ୟତ ('ସେ ଆସିବ'), '-ଉଥିବ' ଅସମ୍ପନ୍ନ ଭବିଷ୍ୟତ ('ସେ ପଢ଼ୁଥିବ'), ଏବଂ '-ଇଥିବ' ସମ୍ପନ୍ନ ଭବିଷ୍ୟତ ('ସେ ସାରିଥିବ') ସୂଚିତ କରେ।",
        ["odia", "kala", "future-tense"],
    ),
    _mcq(
        "p3-odia-kala",
        "'ହୁଏତ ଆଜି ସନ୍ଧ୍ୟାରେ ବର୍ଷା ହୋଇପାରେ' — ଏହି ବାକ୍ୟର କ୍ରିୟାପଦ କେଉଁ କାଳର ଅନ୍ତର୍ଗତ?",
        ["ସାଧାରଣ ବର୍ତ୍ତମାନ", "ସମ୍ପନ୍ନ ଅତୀତ", "ସମ୍ଭାବ୍ୟ ଭବିଷ୍ୟତ", "ଅସମ୍ପନ୍ନ ବର୍ତ୍ତମାନ"],
        2,
        "ଭବିଷ୍ୟତରେ କୌଣସି କାର୍ଯ୍ୟ ଘଟିବାର ସମ୍ଭାବନା ବା ଅନିଶ୍ଚିତତା ('ହୁଏତ', 'ବୋଧହୁଏ', '-ଇପାରେ') ପ୍ରକାଶ ପାଉଥିଲେ ତାହା ସମ୍ଭାବ୍ୟ ଭବିଷ୍ୟତ କାଳ ହୁଏ।",
        ["odia", "kala", "sambhabya"],
    ),
    _cloze(
        "p3-odia-kala",
        "କାଳ ପରିବର୍ତ୍ତନ: 'ରାମ ବହି ପଢ଼ୁଛି' (ଅସମ୍ପନ୍ନ ବର୍ତ୍ତମାନ) କୁ ସମ୍ପନ୍ନ ଅତୀତ କାଳରେ ପରିଣତ କଲେ '{{c1::ରାମ ବହି ପଢ଼ିଥିଲା::ସମ୍ପନ୍ନ ଅତୀତ}}' ହେବ।",
        "ରାମ ବହି ପଢ଼ିଥିଲା",
        "ଅସମ୍ପନ୍ନ ବର୍ତ୍ତମାନ ('ପଢ଼ୁଛି') → ସାଧାରଣ ଅତୀତ ('ପଢ଼ିଲା') → ଅସମ୍ପନ୍ନ ଅତୀତ ('ପଢ଼ୁଥିଲା') → ସମ୍ପନ୍ନ ଅତୀତ ('ପଢ଼ିଥିଲା')। ପ୍ରତ୍ୟୟର ସୂକ୍ଷ୍ମ ପାର୍ଥକ୍ୟ ('-ଉ' ବନାମ '-ଇ') ମନେରଖନ୍ତୁ।",
        ["odia", "kala", "conversion"],
    ),

    # --- 11. p3-odia-kriyabis (5 cards) ---
    _basic(
        "p3-odia-kriyabis",
        "କ୍ରିୟା ବିଶେଷଣ (Adverb) କାହାକୁ କହନ୍ତି ଏବଂ ଏହାର ଚାରୋଟି ମୁଖ୍ୟ ପ୍ରକାର କ'ଣ?",
        "ଯେଉଁ ପଦ କ୍ରିୟାର ଗୁଣ, ଅବସ୍ଥା, ରୀତି, କାଳ, ସ୍ଥାନ ବା ପରିମାଣକୁ ବିଶେଷିତ କରେ ତାହା କ୍ରିୟା ବିଶେଷଣ। ଚାରୋଟି ମୁଖ୍ୟ ପ୍ରକାର: ରୀତିବାଚକ, କାଳବାଚକ, ସ୍ଥାନବାଚକ ଓ ପରିମାଣବାଚକ।",
        "ଉଦାହରଣ: ଧୀରେ ଧୀରେ (ରୀତି), ସର୍ବଦା (କାଳ), ବାହାରେ (ସ୍ଥାନ), ଅତ୍ୟନ୍ତ (ପରିମାଣ)। ଏହା ବାକ୍ୟରେ କ୍ରିୟା କିପରି, କେବେ, କେଉଁଠି ବା କେତେ ପରିମାଣରେ ଘଟୁଛି ତାହା ଦର୍ଶାଏ।",
        ["odia", "kriyabis", "grammar"],
    ),
    _basic(
        "p3-odia-kriyabis",
        "ବିଶେଷଣ (Adjective) ଓ କ୍ରିୟା ବିଶେଷଣ (Adverb) ମଧ୍ୟରେ ମୁଖ୍ୟ ପ୍ରଭେଦ ଉଦାହରଣ ଦେଇ ବୁଝାଅ।",
        "ବିଶେଷଣ ବିଶେଷ୍ୟ ବା ସର୍ବନାମର ଗୁଣ ଦର୍ଶାଏ ('ସେ ଜଣେ ସୁନ୍ଦର ବାଳକ'), କିନ୍ତୁ କ୍ରିୟା ବିଶେଷଣ କ୍ରିୟାର ବିଶେଷତ୍ୱ ପ୍ରକାଶ କରେ ('ସେ ସୁନ୍ଦର ଭାବରେ ଗୀତ ଗାଏ')।",
        "ପରୀକ୍ଷାରେ ଏକା ଶବ୍ଦ ('ଶୀଘ୍ର', 'ଅଳ୍ପ', 'ଭଲ') ବିଭିନ୍ନ ବାକ୍ୟରେ ବିଶେଷଣ ବା କ୍ରିୟା ବିଶେଷଣ ଭାବେ ବ୍ୟବହୃତ ହୋଇପାରେ; ପଦଟି କାହାକୁ ବିଶେଷିତ କରୁଛି ତାହା ଦେଖି ଚିହ୍ନିବାକୁ ହୁଏ।",
        ["odia", "kriyabis", "distinction"],
    ),
    _cloze(
        "p3-odia-kriyabis",
        "'କଇଁଛ ଧୀରେ ଧୀରେ ଚାଲେ' — ଏଠାରେ 'ଧୀରେ ଧୀରେ' ହେଉଛି {{c1::ରୀତିବାଚକ::ପ୍ରକାର}} କ୍ରିୟା ବିଶେଷଣ, କାରଣ ଏହା ଚାଲିବା କ୍ରିୟାର ପ୍ରଣାଳୀ ବା ଢଙ୍ଗକୁ ସୂଚାଉଛି।",
        "ରୀତିବାଚକ",
        "'କିପରି' ପ୍ରଶ୍ନର ଉତ୍ତର ଦେଉଥିବା କ୍ରିୟା ବିଶେଷଣ (ଧୀରେ ଧୀରେ, ଶୀଘ୍ର, ହଠାତ୍, ଚୁପ୍‌ଚାପ୍, ସହଜରେ) ରୀତିବାଚକ ବା ପ୍ରକାରବାଚକ କ୍ରିୟା ବିଶେଷଣ ଅଟେ।",
        ["odia", "kriyabis", "ritibachaka"],
    ),
    _mcq(
        "p3-odia-kriyabis",
        "'ପିଲାମାନେ ଘର ବାହାରେ ଖେଳୁଛନ୍ତି' — ଏହି ବାକ୍ୟରେ 'ବାହାରେ' କେଉଁ ପ୍ରକାରର କ୍ରିୟା ବିଶେଷଣ?",
        ["କାଳବାଚକ", "ସ୍ଥାନବାଚକ", "ରୀତିବାଚକ", "ପରିମାଣବାଚକ"],
        1,
        "କ୍ରିୟାକୁ 'କେଉଁଠି' ପ୍ରଶ୍ନ କଲେ ମିଳୁଥିବା ଉତ୍ତର (ବାହାରେ, ଭିତରେ, ଉପରେ, ତଳେ, ସର୍ବତ୍ର, ଏଠାରେ) ସ୍ଥାନବାଚକ କ୍ରିୟା ବିଶେଷଣ ହୁଏ।",
        ["odia", "kriyabis", "sthanabachaka"],
    ),
    _cloze(
        "p3-odia-kriyabis",
        "କାଳବାଚକ କ୍ରିୟା ବିଶେଷଣ 'କେବେ' ପ୍ରଶ୍ନର ଉତ୍ତର ଦିଏ (ଯଥା: {{c1::ସର୍ବଦା / ପ୍ରତିଦିନ::ଉଦାହରଣ}}), ଏବଂ ପରିମାଣବାଚକ କ୍ରିୟା ବିଶେଷଣ 'କେତେ' ପ୍ରଶ୍ନର ଉତ୍ତର ଦିଏ (ଯଥା: {{c2::ଅତ୍ୟନ୍ତ / ଯଥେଷ୍ଟ::ଉଦାହରଣ}})।",
        "ସର୍ବଦା / ପ୍ରତିଦିନ; ଅତ୍ୟନ୍ତ / ଯଥେଷ୍ଟ",
        "ପ୍ରଶ୍ନ-ସୂତ୍ର ମନେରଖନ୍ତୁ: କିପରି = ରୀତିବାଚକ, କେବେ = କାଳବାଚକ, କେଉଁଠି = ସ୍ଥାନବାଚକ, କେତେ = ପରିମାଣବାଚକ କ୍ରିୟା ବିଶେଷଣ।",
        ["odia", "kriyabis", "classification"],
        mnemonic_note="କିପରି(ରୀତି) | କେବେ(କାଳ) | କେଉଁଠି(ସ୍ଥାନ) | କେତେ(ପରିମାଣ)।",
    ),

    # --- 12. p3-odia-sva (5 cards) ---
    _basic(
        "p3-odia-sva",
        "ଓଡ଼ିଆ ବାକ୍ୟରେ କର୍ତ୍ତାର ପୁରୁଷ ଓ ବଚନ ଅନୁଯାୟୀ କ୍ରିୟାପଦର ଶୁଦ୍ଧ ରୂପ (ବର୍ତ୍ତମାନ ଅସମ୍ପନ୍ନ: 'ପଢ଼୍' ଧାତୁ) ଲେଖ।",
        "ମୁଁ ପଢ଼ୁଛି | ଆମେ ପଢ଼ୁଛୁ | ତୁ ପଢ଼ୁଛୁ | ତୁମେ/ତୁମେମାନେ ପଢ଼ୁଛ | ଆପଣ/ଆପଣମାନେ ପଢ଼ୁଛନ୍ତି | ସେ ପଢ଼ୁଛି | ସେମାନେ/ଗୁରୁଜୀ ପଢ଼ୁଛନ୍ତି।",
        "ଓଡ଼ିଆରେ କ୍ରିୟାପଦ ଲିଙ୍ଗ ଅନୁସାରେ ବଦଳେ ନାହିଁ (ରାମ ଯାଉଛି, ସୀତା ଯାଉଛି), କିନ୍ତୁ ପୁରୁଷ, ବଚନ ଓ ସମ୍ମାନ/ଆଦର ଅନୁସାରେ ନିଶ୍ଚିତ ଭାବରେ ପରିବର୍ତ୍ତିତ ହୁଏ।",
        ["odia", "sva", "purusha"],
    ),
    _basic(
        "p3-odia-sva",
        "ଓଡ଼ିଆରେ ସମ୍ମାନସୂଚକ (ଆଦରାର୍ଥକ) ଏକବଚନ କର୍ତ୍ତା ସହିତ କିପରି କ୍ରିୟାପଦ ବ୍ୟବହୃତ ହୁଏ?",
        "ସମ୍ମାନସୂଚକ ଏକବଚନ କର୍ତ୍ତା (ଯଥା: ଆପଣ, ପିତା, ଶିକ୍ଷକ, ଗୁରୁଜୀ, ମୁଖ୍ୟମନ୍ତ୍ରୀ) ସହିତ ସର୍ବଦା ବହୁବଚନାନ୍ତ କ୍ରିୟାପଦ ('-ଅନ୍ତି', '-ଇଲେ', '-ଇବେ') ବ୍ୟବହୃତ ହୁଏ।",
        "ଉଦାହରଣ: 'ଶିକ୍ଷକ ଶ୍ରେଣୀରେ ପାଠ ପଢ଼ାଉଛନ୍ତି' (ନୁହେଁ 'ପଢ଼ାଉଛି'); 'ଆପଣ କେବେ ଆସିବେ?' (ନୁହେଁ 'ଆସିବ?')। ଏହା ଓଡ଼ିଆ କର୍ତ୍ତା-କ୍ରିୟା ସମ୍ବନ୍ଧର ପ୍ରମୁଖ ନିୟମ।",
        ["odia", "sva", "honorific"],
    ),
    _cloze(
        "p3-odia-sva",
        "ଯୌଗିକ କର୍ତ୍ତା ନିୟମ: ପ୍ରଥମ ପୁରୁଷ ('ମୁଁ') ସହିତ ଦ୍ୱିତୀୟ ବା ତୃତୀୟ ପୁରୁଷ ଯୁକ୍ତ ହେଲେ କ୍ରିୟା ସର୍ବଦା {{c1::ପ୍ରଥମ ପୁରୁଷ ବହୁବଚନ::ପୁରୁଷ ଓ ବଚନ}} ହୁଏ — 'ତୁମେ ଓ ମୁଁ ପୁରୀ {{c2::ଯିବୁ::ଯିବ/ଯିବୁ/ଯିବେ}}'।",
        "ପ୍ରଥମ ପୁରୁଷ ବହୁବଚନ; ଯିବୁ",
        "କ୍ରମ ମନେରଖନ୍ତୁ: ୧ମ + ୨ୟ/୩ୟ = ୧ମ ପୁରୁଷ ବହୁବଚନ ('ଆମେ' କ୍ରିୟା: ଯିବୁ); ୨ୟ + ୩ୟ = ୨ୟ ପୁରୁଷ ବହୁବଚନ ('ତୁମେମାନେ' କ୍ରିୟା: ଯିବ); ୩ୟ + ୩ୟ = ୩ୟ ପୁରୁଷ ବହୁବଚନ ('ସେମାନେ' କ୍ରିୟା: ଯିବେ)।",
        ["odia", "sva", "compound-subject"],
        mnemonic_note="ପ୍ରାଧାନ୍ୟ କ୍ରମ: ୧ମ ପୁରୁଷ > ୨ୟ ପୁରୁଷ > ୩ୟ ପୁରୁଷ।",
    ),
    _basic(
        "p3-odia-sva",
        "ଓଡ଼ିଆ ବ୍ୟାକରଣରେ କର୍ତ୍ତୃବାଚ୍ୟ, କର୍ମବାଚ୍ୟ ଓ ଭାବବାଚ୍ୟର ପାର୍ଥକ୍ୟ ଗୋଟିଏ ଲେଖାଏଁ ଉଦାହରଣ ସହିତ ଲେଖ।",
        "କର୍ତ୍ତୃବାଚ୍ୟ (କର୍ତ୍ତା ପ୍ରଧାନ): 'ରାମ ବହି ପଢ଼ୁଛି' | କର୍ମବାଚ୍ୟ (କର୍ମ ପ୍ରଧାନ): 'ରାମଙ୍କ ଦ୍ୱାରା ବହି ପଢ଼ାଯାଉଛି' | ଭାବବାଚ୍ୟ (ଅକର୍ମକ କ୍ରିୟାର ଭାବ ପ୍ରଧାନ): 'ମୋ ଦ୍ୱାରା ଚାଲି ହେଉନାହିଁ'।",
        "କର୍ମବାଚ୍ୟ କେବଳ ସକର୍ମକ କ୍ରିୟାରେ ଓ ଭାବବାଚ୍ୟ ଅକର୍ମକ କ୍ରିୟାରେ ହୁଏ। କର୍ମବାଚ୍ୟରେ କର୍ତ୍ତାରେ 'ଦ୍ୱାରା' ଯୋଗ ହୋଇ କ୍ରିୟା କର୍ମ ଅନୁସାରେ ପ୍ରୟୋଗ ହୁଏ।",
        ["odia", "sva", "bachya"],
    ),
    _mcq(
        "p3-odia-sva",
        "ଶୁଦ୍ଧ କର୍ତ୍ତା-କ୍ରିୟା ସମ୍ବନ୍ଧ ଥିବା ବାକ୍ୟଟି ବାଛ:",
        [
            "ତୁମେ ଓ ସେ କାଲି କଟକ ଯିବେ।",
            "ତୁମେ ଓ ସେ କାଲି କଟକ ଯିବ।",
            "ତୁମେ ଓ ସେ କାଲି କଟକ ଯିବୁ।",
            "ତୁମେ ଓ ସେ କାଲି କଟକ ଯିବି।",
        ],
        1,
        "ଦ୍ୱିତୀୟ ପୁରୁଷ ('ତୁମେ') ଓ ତୃତୀୟ ପୁରୁଷ ('ସେ') ମିଶି କର୍ତ୍ତା ହେଲେ କ୍ରିୟା ଦ୍ୱିତୀୟ ପୁରୁଷ ବହୁବଚନ ('ତୁମେମାନେ' ଅନୁସାରେ 'ଯିବ') ହୁଏ।",
        ["odia", "sva", "mcq"],
    ),

    # --- 13. p3-odia-err (7 cards) ---
    _basic(
        "p3-odia-err",
        "OPSC ASO ପରୀକ୍ଷାରେ ବାରମ୍ବାର ଆସୁଥିବା ୬ଟି ଶୁଦ୍ଧ ଓଡ଼ିଆ ବନାନ ମନେରଖ: ପୁରସ୍କାର, ଆଶୀର୍ବାଦ, ନୀରୋଗ, ଶାରୀରିକ, ଉଜ୍ଜ୍ୱଳ, ସନ୍ନ୍ୟାସୀ।",
        "ପୁରସ୍କାର (ନୁହେଁ ପୁରଷ୍କାର) | ଆଶୀର୍ବାଦ (ନୁହେଁ ଆଶିର୍ବାଦ/ଆର୍ଶୀବାଦ) | ନୀରୋଗ (ନୁହେଁ ନିରୋଗ) | ଶାରୀରିକ (ନୁହେଁ ଶାରିରୀକ) | ଉଜ୍ଜ୍ୱଳ (ନୁହେଁ ଉଜ୍ୱଳ) | ସନ୍ନ୍ୟାସୀ (ନୁହେଁ ସନ୍ୟାସୀ)।",
        "ସନ୍ଧି ଓ ପ୍ରତ୍ୟୟ ନିୟମ ଜାଣିଲେ ବନାନ ଭୁଲ ହୁଏ ନାହିଁ: ପୁରସ୍+କାର = ପୁରସ୍କାର, ନିଃ+ରୋଗ = ନୀରୋଗ, ଶରୀର+ଇକ = ଶାରୀରିକ, ଉତ୍+ଜ୍ୱଳ = ଉଜ୍ଜ୍ୱଳ, ସମ୍+ନ୍ୟାସୀ = ସନ୍ନ୍ୟାସୀ।",
        ["odia", "err", "banan"],
    ),
    _basic(
        "p3-odia-err",
        "ଆଉ ୬ଟି ଗୁରୁତ୍ୱପୂର୍ଣ୍ଣ ଶୁଦ୍ଧ ଓଡ଼ିଆ ବନାନ ମନେରଖ: ଭୌଗୋଳିକ, ପିପୀଳିକା, ବୁଦ୍ଧିଜୀବୀ, ଐତିହାସିକ, ଆନୁଷଙ୍ଗିକ, ଦୁରବସ୍ଥା।",
        "ଭୌଗୋଳିକ (ଭୂଗୋଳ+ଇକ) | ପିପୀଳିକା (ହ୍ରସ୍ୱ ପି + ଦୀର୍ଘ ପୀ + ହ୍ରସ୍ୱ ଳି + କା) | ବୁଦ୍ଧିଜୀବୀ (ଜୀ, ବୀ ଉଭୟ ଦୀର୍ଘ) | ଐତିହାସିକ (ଇତିହାସ+ଇକ) | ଆନୁଷଙ୍ଗିକ (ଅନୁଷଙ୍ଗ+ଇକ) | ଦୁରବସ୍ଥା (ଦୁଃ+ଅବସ୍ଥା — ନୁହେଁ ଦୂରବସ୍ଥା ବା ଦୁରାବସ୍ଥା)।",
        "'ଦୁଃ + ଅବସ୍ଥା' ସନ୍ଧିରେ ବିସର୍ଗ 'ର୍' ହୋଇ 'ଅ' ସହିତ ମିଶି 'ର' ହୁଏ, ତେଣୁ 'ଦୁରବସ୍ଥା' ଶୁଦ୍ଧ ('ଦୁରାବସ୍ଥା' ଓ 'ଦୂରବସ୍ଥା' ଅଶୁଦ୍ଧ)। 'ଇକ' ପ୍ରତ୍ୟୟରେ ଆଦି ସ୍ୱରର ବୃଦ୍ଧି ହୁଏ।",
        ["odia", "err", "banan"],
        mnemonic_note="ଦୁଃ + ଅବସ୍ଥା = ଦୁରବସ୍ଥା (ହ୍ରସ୍ୱ 'ଦୁ', ଆ-କାର ନାହିଁ!)।",
    ),
    _cloze(
        "p3-odia-err",
        "'ଇନ୍'-ଅନ୍ତ ଶବ୍ଦ (ମନ୍ତ୍ରୀ, ପକ୍ଷୀ, ପ୍ରାଣୀ, ଯୋଗୀ) ସମାସରେ ପୂର୍ବପଦ ହେଲେ ଦୀର୍ଘ 'ଈ' ହ୍ରସ୍ୱ 'ଇ' ହୋଇଯାଏ: ମନ୍ତ୍ରୀ + ମଣ୍ଡଳ = {{c1::ମନ୍ତ୍ରିମଣ୍ଡଳ::ଶୁଦ୍ଧ ବନାନ}}, ପକ୍ଷୀ + ରାଜ = {{c2::ପକ୍ଷିରାଜ::ଶୁଦ୍ଧ ବନାନ}}।",
        "ମନ୍ତ୍ରିମଣ୍ଡଳ; ପକ୍ଷିରାଜ",
        "ସଂସ୍କୃତ-ଆଧାରିତ ଓଡ଼ିଆ ବ୍ୟାକରଣ ଅନୁଯାୟୀ ମନ୍ତ୍ରିମଣ୍ଡଳ, ପକ୍ଷିରାଜ, ପ୍ରାଣିବିଦ୍ୟା, ଯୋଗିବର ଓ ସ୍ୱାମିଭକ୍ତି ଆଦି ସମାସପଦରେ ହ୍ରସ୍ୱ 'ଇ'-କାର ଶୁଦ୍ଧ।",
        ["odia", "err", "samasa-banan"],
    ),
    _basic(
        "p3-odia-err",
        "ବିଶେଷଣରେ ଏକାସଙ୍ଗେ 'ଯ' ଓ 'ତା' ପ୍ରତ୍ୟୟ ଯୋଗଜନିତ ଅଶୁଦ୍ଧି (ଯଥା: ଦାରିଦ୍ର୍ୟତା, ଉତ୍କର୍ଷତା, ସୌନ୍ଦର୍ଯ୍ୟତା) କିପରି ସଂଶୋଧନ କରିବ?",
        "ଶୁଦ୍ଧ ରୂପ: ଦାରିଦ୍ର୍ୟ ବା ଦରିଦ୍ରତା (ନୁହେଁ ଦାରିଦ୍ର୍ୟତା) | ଉତ୍କର୍ଷ (ନୁହେଁ ଉତ୍କର୍ଷତା) | ସୌନ୍ଦର୍ଯ୍ୟ ବା ସୁନ୍ଦରତା (ନୁହେଁ ସୌନ୍ଦର୍ଯ୍ୟତା) | ଧୈର୍ଯ୍ୟ ବା ଧୀରତା (ନୁହେଁ ଧୈର୍ଯ୍ୟତା)।",
        "ଗୋଟିଏ ଭାବବାଚକ ବିଶେଷ୍ୟରେ ଦୁଇଟି ଭାବବାଚକ ପ୍ରତ୍ୟୟ ('-ଯ' ଏବଂ '-ତା') ଏକାସାଙ୍ଗରେ ଯୋଗ କରିବା ବାହୁଲ୍ୟ ଦୋଷ ଅଟେ।",
        ["odia", "err", "pratyaya"],
    ),
    _cloze(
        "p3-odia-err",
        "ବଚନଗତ ପୁନରୁକ୍ତି ଦୋଷ: 'ସବୁ ଛାତ୍ରମାନେ ଆସିଛନ୍ତି' ଅଶୁଦ୍ଧ; ଶୁଦ୍ଧ ବାକ୍ୟ ହେଉଛି '{{c1::ସବୁ ଛାତ୍ର ଆସିଛନ୍ତି::ଶୁଦ୍ଧ ବାକ୍ୟ}}' ଅଥବା 'ଛାତ୍ରମାନେ ଆସିଛନ୍ତି'।",
        "ସବୁ ଛାତ୍ର ଆସିଛନ୍ତି",
        "'ସବୁ', 'ସମସ୍ତ', 'ଅନେକ' ବା ସଂଖ୍ୟାବାଚକ ଶବ୍ଦ ('ପାଞ୍ଚଟି') ପୂର୍ବରୁ ଥିଲେ ବିଶେଷ୍ୟରେ ପୁଣି '-ମାନେ' ବା '-ଗୁଡ଼ିକ' ବହୁବଚନ ଚିହ୍ନ ଯୋଗ କରିବା ଅଶୁଦ୍ଧ।",
        ["odia", "err", "bachana"],
    ),
    _basic(
        "p3-odia-err",
        "ଓଡ଼ିଆ ବାକ୍ୟରେ ବାରମ୍ବାର ପଚରାଯାଉଥିବା ୫ଟି ପୁନରୁକ୍ତି (Redundancy) ଅଶୁଦ୍ଧି ଓ ତାହାର ଶୁଦ୍ଧ ରୂପ ଲେଖ।",
        "କେବଳ ମାତ୍ର → କେବଳ/ମାତ୍ର | ଅଶ୍ରୁଜଳ → ଅଶ୍ରୁ | ସପରିବାର ସହିତ → ସପରିବାର (ବା ପରିବାର ସହିତ) | ନିରପରାଧୀ → ନିରପରାଧ | ପୁନରାବୃତ୍ତି କରିବା → ପୁନରାବୃତ୍ତି କରିବା ଠିକ୍, କିନ୍ତୁ 'ପୁଣି ପୁନରାବୃତ୍ତି' ଅଶୁଦ୍ଧ।",
        "'ସପରିବାର' ଅର୍ଥ 'ପରିବାର ସହିତ', ତେଣୁ ପୁଣି 'ସହିତ' ଲେଖିବା ପୁନରୁକ୍ତି ଦୋଷ। ସେହିପରି 'ଅଶ୍ରୁ' ଅର୍ଥ ଆଖିର ଜଳ ଏବଂ 'ନିରପରାଧ' ସ୍ୱୟଂ ବିଶେଷଣ ('ନିରପରାଧୀ' ଅଶୁଦ୍ଧ)।",
        ["odia", "err", "punarukti"],
    ),
    _mcq(
        "p3-odia-err",
        "ନିମ୍ନଲିଖିତ ମଧ୍ୟରୁ କେଉଁ ବନାନଟି ସମ୍ପୂର୍ଣ୍ଣ ଶୁଦ୍ଧ?",
        ["କବିୟିତ୍ରୀ", "କବୟିତ୍ରୀ", "କବୀଯିତ୍ରୀ", "କବୟୀତ୍ରୀ"],
        1,
        "'କବି' ଶବ୍ଦର ଶୁଦ୍ଧ ସ୍ତ୍ରୀଲିଙ୍ଗ ରୂପ ହେଉଛି 'କବୟିତ୍ରୀ' (କ + ବ + ୟି + ତ୍ରୀ)। ସେହିପରି ଶୁଦ୍ଧ ବନାନ: ମୁହୂର୍ତ୍ତ, ଶୁଶ୍ରୂଷା, ଜ୍ୟୋତ୍ସ୍ନା, ସମୀଚୀନ।",
        ["odia", "err", "banan-mcq"],
    ),

    # --- 14. p3-odia-syn (6 cards) ---
    _basic(
        "p3-odia-syn",
        "'ଜଳ' ପ୍ରତିଶବ୍ଦରେ 'ଜ', 'ଦ' ଓ 'ଧି' ଯୋଗ କରି ପଦ୍ମ, ମେଘ ଓ ସମୁଦ୍ରର ପ୍ରତିଶବ୍ଦ ମନେରଖିବାର ସୂତ୍ର କ'ଣ?",
        "ଜଳ + ଜ (ଜାତ) = ପଦ୍ମ (ଜଳଜ, ବାରିଜ, ଅମ୍ବୁଜ, ସରୋଜ, ପଙ୍କଜ) | ଜଳ + ଦ (ଦାତା) = ମେଘ (ଜଳଦ, ବାରିଦ, ନୀରଦ, ଅମ୍ବୁଦ, ପୟୋଦ) | ଜଳ + ଧି (ଧାରଣକାରୀ) = ସମୁଦ୍ର (ଜଳଧି, ବାରିଧି, ପୟୋଧି, ଅମ୍ବୁଧି)।",
        "ଏହି ଗୋଟିଏ ସୂତ୍ର ମନେରଖିଲେ ଓଡ଼ିଆ ପରୀକ୍ଷାରେ ପଦ୍ମ, ମେଘ ଓ ସମୁଦ୍ରର ୧୫ରୁ ଅଧିକ ପ୍ରତିଶବ୍ଦ କୌଣସି ଭ୍ରମ ବିନା ତୁରନ୍ତ ଚିହ୍ନିହେବ।",
        ["odia", "synonyms", "mnemonic"],
        mnemonic_note="+ଜ = ପଦ୍ମ | +ଦ = ମେଘ | +ଧି = ସମୁଦ୍ର।",
    ),
    _basic(
        "p3-odia-syn",
        "'ଅଗ୍ନି' ଓ 'ବାୟୁ' ଶବ୍ଦର ପ୍ରମୁଖ ପ୍ରତିଶବ୍ଦଗୁଡ଼ିକ ଲେଖ (ସୂକ୍ଷ୍ମ ପାର୍ଥକ୍ୟ 'ଅନଳ' ବନାମ 'ଅନିଳ' ସହିତ)।",
        "ଅଗ୍ନି: ଅନଳ, ପାବକ, ବହ୍ନି, ହୁତାଶନ, ବୈଶ୍ୱାନର, ଦହନ | ବାୟୁ: ଅନିଳ, ପବନ, ସମୀର, ସମୀରଣ, ମରୁତ, ବାତ, ପ୍ରଭଞ୍ଜନ।",
        "OPSC ପରୀକ୍ଷାର ସବୁଠୁ ପ୍ରିୟ ଯୋଡ଼ି ହେଉଛି 'ଅନଳ' (ଅଗ୍ନି) ବନାମ 'ଅନିଳ' (ବାୟୁ)। ହ୍ରସ୍ୱ 'ଇ'-କାର ଥିଲେ ବାୟୁ ('ଅନିଳ'), ନ ଥିଲେ ଅଗ୍ନି ('ଅନଳ')।",
        ["odia", "synonyms", "agni-bayu"],
    ),
    _basic(
        "p3-odia-syn",
        "'ପୃଥିବୀ', 'ଚନ୍ଦ୍ର' ଓ 'ଆକାଶ' ଶବ୍ଦର ୫ଟି ଲେଖାଏଁ ମୁଖ୍ୟ ଓଡ଼ିଆ ପ୍ରତିଶବ୍ଦ ଲେଖ।",
        "ପୃଥିବୀ: ଧରା, ଧରିତ୍ରୀ, ବସୁଧା, ବସୁନ୍ଧରା, ମହୀ, ଅବନୀ | ଚନ୍ଦ୍ର: ଶଶୀ, ଶଶାଙ୍କ, ଇନ୍ଦୁ, ସୁଧାକର, ନିଶାକର, ମୟଙ୍କ, ହିମାଂଶୁ | ଆକାଶ: ଗଗନ, ନଭ, ବ୍ୟୋମ, ଅମ୍ବର, ଅନ୍ତରୀକ୍ଷ।",
        "ଧ୍ୟାନ ଦିଅନ୍ତୁ: 'ନିଶାକର' = ଚନ୍ଦ୍ର (ରାତ୍ରିର କର୍ତ୍ତା), କିନ୍ତୁ 'ଦିବାକର' = ସୂର୍ଯ୍ୟ (ଦିନର କର୍ତ୍ତା); 'ଅମ୍ବର' = ଆକାଶ (ତଥା ବସ୍ତ୍ର)।",
        ["odia", "synonyms", "nature"],
    ),
    _basic(
        "p3-odia-syn",
        "'ପର୍ବତ', 'ନଦୀ', 'ବୃକ୍ଷ' ଓ 'ପୁଷ୍ପ' ଶବ୍ଦର ପ୍ରମୁଖ ପ୍ରତିଶବ୍ଦଗୁଡ଼ିକ କ'ଣ?",
        "ପର୍ବତ: ଗିରି, ଶୈଳ, ଅଚଳ, ନଗ, ଭୂଧର, ମହୀଧର, ଅଦ୍ରି | ନଦୀ: ସରିତା, ତଟିନୀ, ତରଙ୍ଗିଣୀ, ସ୍ରୋତସ୍ୱିନୀ, ନିମ୍ନଗା | ବୃକ୍ଷ: ତରୁ, ଦ୍ରୁମ, ପାଦପ, ବିଟପୀ, ମହୀରୁହ | ପୁଷ୍ପ: କୁସୁମ, ସୁମନ, ପ୍ରସୂନ, ଫୁଲ।",
        "ପର୍ବତକୁ 'ଅଚଳ' (ଯାହା ଚଳେ ନାହିଁ) ଓ 'ନଗ' (ଯାହା ଗମନ କରେ ନାହିଁ) କହନ୍ତି; ବୃକ୍ଷକୁ ପାଦ (ମୂଳ) ଦ୍ୱାରା ଜଳ ପାନ କରୁଥିବାରୁ 'ପାଦପ' କହନ୍ତି।",
        ["odia", "synonyms", "nature"],
    ),
    _cloze(
        "p3-odia-syn",
        "'ହସ୍ତୀ'ର ପ୍ରତିଶବ୍ଦ {{c1::ଗଜ, କୁଞ୍ଜର, ମାତଙ୍ଗ, ଦ୍ୱିପ::ହସ୍ତୀ ପ୍ରତିଶବ୍ଦ}} ଏବଂ 'ଅଶ୍ୱ'ର ପ୍ରତିଶବ୍ଦ {{c2::ଘୋଟକ, ତୁରଗ, ତୁରଙ୍ଗ, ବାଜୀ, ହୟ::ଅଶ୍ୱ ପ୍ରତିଶବ୍ଦ}} ଅଟେ।",
        "ଗଜ, କୁଞ୍ଜର, ମାତଙ୍ଗ, ଦ୍ୱିପ; ଘୋଟକ, ତୁରଗ, ତୁରଙ୍ଗ, ବାଜୀ, ହୟ",
        "ଶୁଣ୍ଢ ଓ ପାଟି ଉଭୟ ଦ୍ୱାରା ପାନ କରୁଥିବାରୁ ହାତୀକୁ 'ଦ୍ୱିପ' (ଦୀର୍ଘ 'ଦ୍ୱୀପ' = island ନୁହେଁ, ହ୍ରସ୍ୱ 'ଦ୍ୱିପ' = ହସ୍ତୀ!) କହନ୍ତି।",
        ["odia", "synonyms", "animals"],
    ),
    _mcq(
        "p3-odia-syn",
        "ନିମ୍ନଲିଖିତ ମଧ୍ୟରୁ କେଉଁ ଶବ୍ଦଟି 'ପକ୍ଷୀ'ର ପ୍ରତିଶବ୍ଦ ନୁହେଁ?",
        ["ବିହଗ", "ଖଗ", "ଦ୍ୱିଜ", "ତୁରଗ"],
        3,
        "ବିହଗ, ବିହଙ୍ଗ, ଖଗ, ଦ୍ୱିଜ ଓ ଅଣ୍ଡଜ ହେଉଛନ୍ତି 'ପକ୍ଷୀ'ର ପ୍ରତିଶବ୍ଦ। କିନ୍ତୁ 'ତୁରଗ' (ତୁରଙ୍ଗ) ହେଉଛି 'ଅଶ୍ୱ' (ଘୋଡ଼ା)ର ପ୍ରତିଶବ୍ଦ।",
        ["odia", "synonyms", "mcq"],
    ),

    # --- 15. p3-odia-ant (6 cards) ---
    _basic(
        "p3-odia-ant",
        "OPSC ASO ପାଇଁ ଅତ୍ୟନ୍ତ ଗୁରୁତ୍ୱପୂର୍ଣ୍ଣ ୬ଟି ବିପରୀତ ଶବ୍ଦ ଯୋଡ଼ି ମନେରଖ: ଅନୁକୂଳ, ଅନୁରାଗ, ଅର୍ପଣ, ଆବିର୍ଭାବ, ଆୟ, ଉନ୍ନତି।",
        "ଅନୁକୂଳ ↔ ପ୍ରତିକୂଳ | ଅନୁରାଗ ↔ ବିରାଗ | ଅର୍ପଣ ↔ ଗ୍ରହଣ | ଆବିର୍ଭାବ ↔ ତିରୋଭାବ | ଆୟ ↔ ବ୍ୟୟ | ଉନ୍ନତି ↔ ଅବନତି।",
        "'ଆବିର୍ଭାବ' (ପ୍ରକଟ ହେବା) ର ବିପରୀତ 'ତିରୋଭାବ' (ଅଦୃଶ୍ୟ ହେବା) ଏବଂ 'ଅନୁରାଗ' (ଆସକ୍ତି/ପ୍ରେମ) ର ବିପରୀତ 'ବିରାଗ' (ଉଦାସୀନତା) ବାରମ୍ବାର ପରୀକ୍ଷାରେ ପଚରାଯାଏ।",
        ["odia", "antonyms", "vocab"],
    ),
    _basic(
        "p3-odia-ant",
        "ଆଉ ୬ଟି ବହୁଳ ପଚରାଯାଉଥିବା ଓଡ଼ିଆ ବିପରୀତ ଶବ୍ଦ ଯୋଡ଼ି: ଉଦୟ, କୃତଜ୍ଞ, ଖ୍ୟାତି, ଗରିମା, ପ୍ରାଚୀନ, ସଜ୍ଜନ।",
        "ଉଦୟ ↔ ଅସ୍ତ | କୃତଜ୍ଞ ↔ କୃତଘ୍ନ | ଖ୍ୟାତି ↔ ଅପଖ୍ୟାତି | ଗରିମା ↔ ଲଘିମା | ପ୍ରାଚୀନ ↔ ଅର୍ବାଚୀନ | ସଜ୍ଜନ ↔ ଦୁର୍ଜନ।",
        "ଉପକାର ସ୍ୱୀକାର କରୁଥିବା ବ୍ୟକ୍ତି 'କୃତଜ୍ଞ' ଓ ଉପକାର ଭୁଲିଯାଉଥିବା ବ୍ୟକ୍ତି 'କୃତଘ୍ନ'। 'ପ୍ରାଚୀନ'ର ତତ୍ସମ ବିପରୀତ 'ଅର୍ବାଚୀନ' (ନୂତନ/ଆଧୁନିକ)।",
        ["odia", "antonyms", "vocab"],
    ),
    _basic(
        "p3-odia-ant",
        "ଏହି ୬ଟି ଶାସ୍ତ୍ରୀୟ ବିପରୀତ ଶବ୍ଦ ମନେରଖ: ସାକ୍ଷର, ସୁଲଭ, ସ୍ଥାବର, ହର୍ଷ, ଆସ୍ତିକ, ଐହିକ।",
        "ସାକ୍ଷର ↔ ନିରକ୍ଷର | ସୁଲଭ ↔ ଦୁର୍ଲଭ | ସ୍ଥାବର ↔ ଜଙ୍ଗମ | ହର୍ଷ ↔ ବିଷାଦ | ଆସ୍ତିକ ↔ ନାସ୍ତିକ | ଐହିକ ↔ ପାରତ୍ରିକ।",
        "ସ୍ଥିର ସମ୍ପତ୍ତି ବା ଅଚଳ ବସ୍ତୁ 'ସ୍ଥାବର' ଏବଂ ଗତିଶୀଳ ବସ୍ତୁ 'ଜଙ୍ଗମ'। ଏହି ଲୋକ ସମ୍ବନ୍ଧୀୟ 'ଐହିକ' ଓ ପରଲୋକ ସମ୍ବନ୍ଧୀୟ 'ପାରତ୍ରିକ' ଅଟେ।",
        ["odia", "antonyms", "tatsama"],
    ),
    _cloze(
        "p3-odia-ant",
        "ଉପସର୍ଗ-ଭିତ୍ତିକ ବିପରୀତ: ଆକର୍ଷଣ ↔ {{c1::ବିକର୍ଷଣ::ବିପରୀତ}}, ଉର୍ବର ↔ {{c2::ଅନୁର୍ବର::ବିପରୀତ}} (ବା ଊଷର), ଏବଂ ସକ୍ରିୟ ↔ {{c3::ନିଷ୍କ୍ରିୟ::ବିପରୀତ}}।",
        "ବିକର୍ଷଣ; ଅନୁର୍ବର; ନିଷ୍କ୍ରିୟ",
        "ଅନେକ ତତ୍ସମ ଶବ୍ଦରେ 'ଅ-', 'ଅନ୍-', 'ନିଃ-', 'ବି-', 'ପ୍ରତି-', 'ଅପ-' ଉପସର୍ଗ ଯୋଗ କରି ବିପରୀତ ଶବ୍ଦ ଗଠିତ ହୁଏ, କିନ୍ତୁ ଶବ୍ଦଟିର ତତ୍ସମ/ତଦ୍ଭବ ସ୍ତର ସମାନ ରହିବା ଜରୁରୀ।",
        ["odia", "antonyms", "prefixes"],
    ),
    _cloze(
        "p3-odia-ant",
        "'ମୂକ' (ଯେ କଥା କହିପାରେ ନାହିଁ) ଶବ୍ଦର ସଠିକ୍ ବିପରୀତ ଶବ୍ଦ ହେଉଛି {{c1::ବାଚାଳ::ଅଧିକ କଥା କହୁଥିବା ବ୍ୟକ୍ତି}}, ଏବଂ 'ସଂକ୍ଷିପ୍ତ'ର ବିପରୀତ ହେଉଛି {{c2::ବିସ୍ତୃତ::ବିପରୀତ}}।",
        "ବାଚାଳ; ବିସ୍ତୃତ",
        "ଏହିପରି ଆଉ ଦୁଇଟି ପ୍ରସିଦ୍ଧ ଯୋଡ଼ି: କନିଷ୍ଠ (ସାନ) ↔ ଜ୍ୟେଷ୍ଠ (ବଡ଼), ଏବଂ ଅମୃତ ↔ ବିଷ (ବା ଗରଳ)।",
        ["odia", "antonyms", "cloze"],
    ),
    _mcq(
        "p3-odia-ant",
        "'ଗରିମା' ଶବ୍ଦର ସଠିକ୍ ବିପରୀତ ଶବ୍ଦ କ'ଣ?",
        ["ମହିମା", "ଲଘିମା", "ଅଣିମା", "ପୂର୍ଣ୍ଣିମା"],
        1,
        "'ଗୁରୁ + ଇମନ୍' = ଗରିମା (ଗୌରବ/ଗୁରୁତ୍ୱ) ଏବଂ 'ଲଘୁ + ଇମନ୍' = ଲଘିମା (ଲଘୁତା/କ୍ଷୁଦ୍ରତା)। ତେଣୁ 'ଗରିମା'ର ସଠିକ୍ ବିପରୀତ ଶବ୍ଦ ହେଉଛି 'ଲଘିମା'।",
        ["odia", "antonyms", "mcq"],
    ),

    # --- 16. p3-odia-rearr (5 cards) ---
    _basic(
        "p3-odia-rearr",
        "ଓଡ଼ିଆ ବାକ୍ୟ ଗଠନର ମୌଳିକ ପଦକ୍ରମ (Word Order) ନିୟମ କ'ଣ?",
        "ଓଡ଼ିଆ ବାକ୍ୟର ସ୍ୱାଭାବିକ ପଦକ୍ରମ ହେଉଛି: କର୍ତ୍ତା + କର୍ମ + କ୍ରିୟା (SOV)। ସମାପିକା କ୍ରିୟା ସର୍ବଦା ବାକ୍ୟର ଶେଷରେ ବସେ।",
        "ଉଦାହରଣ: 'ରାମ (କର୍ତ୍ତା) ବହି (କର୍ମ) ପଢ଼ୁଛି (କ୍ରିୟା)'। ବିଶେଷଣ ପଦ ସର୍ବଦା ବିଶେଷ୍ୟ ପୂର୍ବରୁ ଓ କ୍ରିୟା ବିଶେଷଣ ସାଧାରଣତଃ କ୍ରିୟା ପୂର୍ବରୁ ବସେ।",
        ["odia", "rearr", "syntax"],
        mnemonic_note="ଓଡ଼ିଆ ପଦକ୍ରମ = କର୍ତ୍ତା → (ସମୟ/ସ୍ଥାନ) → କର୍ମ → ସମାପିକା କ୍ରିୟା।",
    ),
    _basic(
        "p3-odia-rearr",
        "ଅସଜଡ଼ା ଓଡ଼ିଆ ବାକ୍ୟାଂଶ (କ-ଖ-ଗ-ଘ) କୁ ଶୀଘ୍ର ସଜାଇବାର ତିନୋଟି ପ୍ରମୁଖ କୌଶଳ କ'ଣ?",
        "୧. ସମାପିକା କ୍ରିୟା ଥିବା ଅଂଶକୁ ବାକ୍ୟର ଶେଷରେ ରଖ। ୨. କର୍ତ୍ତା ବା ସମୟ/ସ୍ଥାନସୂଚକ ପ୍ରାରମ୍ଭିକ ଅଂଶ ଚିହ୍ନ। ୩. ସମ୍ବନ୍ଧ ପଦ ('-ର/-ଙ୍କ'), ଅସମାପିକା କ୍ରିୟା ('-ଇ/-ଇଲେ') ଓ ଯୋଜକ ('ଓ/କିନ୍ତୁ/ତେଣୁ')ର କ୍ରମ ମିଳାଅ।",
        "ଅସମାପିକା କ୍ରିୟା ଥିବା ଅଂଶ ('ସକାଳୁ ଉଠି', 'ପରୀକ୍ଷାରେ ଉତ୍ତୀର୍ଣ୍ଣ ହୋଇ') ସର୍ବଦା ମୁଖ୍ୟ ସମାପିକା କ୍ରିୟା ପୂର୍ବରୁ ବସେ; ଏହା ସାହାଯ୍ୟରେ ୨-୩ଟି ଭୁଲ ବିକଳ୍ପ ସହଜରେ ବାଦ୍ ଦିଆଯାଏ।",
        ["odia", "rearr", "strategy"],
    ),
    _cloze(
        "p3-odia-rearr",
        "ଓଡ଼ିଆ ବାକ୍ୟରେ ବିଶେଷଣ ପଦ {{c1::ବିଶେଷ୍ୟ ପୂର୍ବରୁ::ସ୍ଥାନ}} ବସେ ଏବଂ ସମ୍ବନ୍ଧ ପଦ ('ଓଡ଼ିଶାର', 'ଦେଶର') ଯାହା ସହିତ ସମ୍ବନ୍ଧିତ ତାହାର {{c2::ଠିକ୍ ପୂର୍ବରୁ::ସ୍ଥାନ}} ବସେ।",
        "ବିଶେଷ୍ୟ ପୂର୍ବରୁ; ଠିକ୍ ପୂର୍ବରୁ",
        "ଉଦାହରଣ: 'ଓଡ଼ିଶାର ପ୍ରାଚୀନ କଳାକୃତି ବିଶ୍ୱପ୍ରସିଦ୍ଧ' — ଏଠାରେ 'ଓଡ଼ିଶାର' ସମ୍ବନ୍ଧ ପଦ ଓ 'ପ୍ରାଚୀନ' ବିଶେଷଣ ପଦ ବିଶେଷ୍ୟ 'କଳାକୃତି'ର ପୂର୍ବରୁ ବସିଛି।",
        ["odia", "rearr", "word-order"],
    ),
    _cloze(
        "p3-odia-rearr",
        "ଯୌଗିକ ବା ଜଟିଳ ଓଡ଼ିଆ ବାକ୍ୟରେ 'ଯଦି ... ତେବେ', 'ଯେତେବେଳେ ... ସେତେବେଳେ' ଏବଂ 'ଯଦ୍ୟପି ... ତଥାପି' ମଧ୍ୟରୁ ପ୍ରଥମ ଯୋଜକ {{c1::ପ୍ରଥମ ଖଣ୍ଡବାକ୍ୟରେ::ସ୍ଥାନ}} ଓ ଦ୍ୱିତୀୟଟି {{c2::ଦ୍ୱିତୀୟ ଖଣ୍ଡବାକ୍ୟରେ::ସ୍ଥାନ}} ବସେ।",
        "ପ୍ରଥମ ଖଣ୍ଡବାକ୍ୟରେ; ଦ୍ୱିତୀୟ ଖଣ୍ଡବାକ୍ୟରେ",
        "ସପେକ୍ଷ ସର୍ବନାମ ଓ ଅବ୍ୟୟ ଯୋଡ଼ି (ଯେ-ସେ, ଯେଉଁଠି-ସେଉଁଠି, ଯଦି-ତେବେ) ଅସଜଡ଼ା ବାକ୍ୟ ପୁନର୍ବିନ୍ୟାସରେ ନିଶ୍ଚିତ ଯୋଡ଼ି (mandatory pair) ଗଠନ କରନ୍ତି।",
        ["odia", "rearr", "connectors"],
    ),
    _mcq(
        "p3-odia-rearr",
        "ଅସଜଡ଼ା ପଦଗୁଡ଼ିକୁ ସଜାଇ ଶୁଦ୍ଧ ବାକ୍ୟ ଗଠନ କର: (କ) ବାୟୁରେ ଭ୍ରମଣ କଲେ / (ଖ) ଶରୀର ଓ ମନ / (ଗ) ପ୍ରଭାତର ନିର୍ମଳ / (ଘ) ସୁସ୍ଥ ଓ ସତେଜ ରହେ।",
        ["ଗ-କ-ଖ-ଘ", "କ-ଗ-ଖ-ଘ", "ଖ-ଗ-କ-ଘ", "ଗ-ଖ-ଘ-କ"],
        0,
        "ବିଶେଷଣ 'ପ୍ରଭାତର ନିର୍ମଳ' (ଗ) ଠିକ୍ ବିଶେଷ୍ୟ 'ବାୟୁରେ ଭ୍ରମଣ କଲେ' (କ) ପୂର୍ବରୁ ବସିବ, ତା'ପରେ କର୍ତ୍ତା 'ଶରୀର ଓ ମନ' (ଖ) ଓ ଶେଷରେ ସମାପିକା କ୍ରିୟା 'ସୁସ୍ଥ ଓ ସତେଜ ରହେ' (ଘ) ବସିବ।",
        ["odia", "rearr", "mcq"],
    ),

    # --- 17. p3-odia-rc (5 cards) ---
    _basic(
        "p3-odia-rc",
        "ଓଡ଼ିଆ ଅନୁଚ୍ଛେଦ (Comprehension) ପ୍ରଶ୍ନ ସମାଧାନ କରିବାର ସର୍ବୋତ୍ତମ ପଦ୍ଧତି କ'ଣ?",
        "ପ୍ରଥମେ ପ୍ରଶ୍ନଗୁଡ଼ିକୁ ଦ୍ରୁତ ପଢ଼ି ମୁଖ୍ୟ ଶବ୍ଦ ଚିହ୍ନଟ କର, ତା'ପରେ ଅନୁଚ୍ଛେଦଟିକୁ ଧ୍ୟାନପୂର୍ବକ ପଢ଼ି କେବଳ ଅନୁଚ୍ଛେଦରେ ଥିବା ତଥ୍ୟ ଆଧାରରେ ଉତ୍ତର ବାଛ।",
        "ନିଜର ବାହ୍ୟ ଧାରଣା ନୁହେଁ, ବରଂ ଅନୁଚ୍ଛେଦରେ ଲିଖିତ ତଥ୍ୟ ଓ ଭାବ ଅନୁଯାୟୀ ଉତ୍ତର ଦେବା ଉଚିତ। ଶୀର୍ଷକ ପ୍ରଶ୍ନ ପାଇଁ ସମଗ୍ର ଅନୁଚ୍ଛେଦର କେନ୍ଦ୍ରୀୟ ଭାବ ଖୋଜନ୍ତୁ।",
        ["odia", "rc", "strategy"],
    ),
    _basic(
        "p3-odia-rc",
        "ଅନୁଚ୍ଛେଦରେ ପଚରାଯାଉଥିବା 'ମୂଳ ଭାବ' (Main Idea) ଓ 'ଶୀର୍ଷକ' (Title) କିପରି ଚିହ୍ନିବ?",
        "ଶୀର୍ଷକ ସଂକ୍ଷିପ୍ତ, ସାର୍ଥକ ଏବଂ ସମଗ୍ର ଅନୁଚ୍ଛେଦର ବିଷୟବସ୍ତୁକୁ ପ୍ରତିଫଳିତ କରିବା ଉଚିତ — ଏହା କେବଳ ଗୋଟିଏ ବାକ୍ୟର ସୀମିତ ତଥ୍ୟ ନ ହୋଇ ସମ୍ପୂର୍ଣ୍ଣ ଲେଖାର ସାରାଂଶ ହେବ।",
        "ସାଧାରଣତଃ ଅନୁଚ୍ଛେଦର ପ୍ରଥମ ଓ ଶେଷ ବାକ୍ୟରେ ଲେଖକଙ୍କର କେନ୍ଦ୍ରୀୟ ବିଷୟବସ୍ତୁ ବା ନିଷ୍କର୍ଷ ସ୍ପଷ୍ଟ ଭାବରେ ପ୍ରକାଶ ପାଇଥାଏ।",
        ["odia", "rc", "title"],
    ),
    _cloze(
        "p3-odia-rc",
        "ଅନୁଚ୍ଛେଦ-ଆଧାରିତ ଶବ୍ଦାର୍ଥ ପ୍ରଶ୍ନରେ ଶବ୍ଦଟିର {{c1::ପ୍ରସଙ୍ଗାନୁସାରୀ ଅର୍ଥ::ମାନଦଣ୍ଡ}} ବାଛିବା ଉଚିତ, ଯାହା ସେହି ନିର୍ଦ୍ଦିଷ୍ଟ ବାକ୍ୟର ଭାବକୁ ଅକ୍ଷୁଣ୍ଣ ରଖେ।",
        "ପ୍ରସଙ୍ଗାନୁସାରୀ ଅର୍ଥ",
        "ଓଡ଼ିଆରେ ଗୋଟିଏ ଶବ୍ଦର ଏକାଧିକ ଅର୍ଥ ଥାଇପାରେ (ଯଥା: 'କର' = ହାତ, କିରଣ ବା ଟିକସ; 'ଅର୍ଥ' = ମାନେ ବା ଧନ)। ତେଣୁ ବାକ୍ୟର ପ୍ରସଙ୍ଗ ଦେଖି ଉତ୍ତର ବାଛିବା ଜରୁରୀ।",
        ["odia", "rc", "vocabulary"],
    ),
    _cloze(
        "p3-odia-rc",
        "ଅନୁଚ୍ଛେଦରେ 'ନିମ୍ନଲିଖିତ ମଧ୍ୟରୁ କେଉଁଟି ସତ୍ୟ ନୁହେଁ' ଭଳି ନକାରାତ୍ମକ ପ୍ରଶ୍ନ ପଢ଼ିବାବେଳେ '{{c1::ନୁହେଁ::ମୁଖ୍ୟ ଶବ୍ଦ}}' ଶବ୍ଦଟିକୁ ବିଶେଷ ଧ୍ୟାନ ଦେଇ ଚାରୋଟି ଯାକ ବିକଳ୍ପକୁ ଅନୁଚ୍ଛେଦ ସହିତ ମିଳାଇବା ଉଚିତ।",
        "ନୁହେଁ",
        "ପରୀକ୍ଷାର ସମୟ ଚାପରେ ଅନେକ ପ୍ରାର୍ଥୀ 'ନୁହେଁ' ଶବ୍ଦ ନ ଦେଖି ପ୍ରଥମ ସତ୍ୟ ବିକଳ୍ପରେ ଚିହ୍ନ ଦେଇଦିଅନ୍ତି। ସର୍ବଦା ପ୍ରଶ୍ନର ଶେଷ ପଦଟିକୁ ଭଲ ଭାବେ ପଢ଼ନ୍ତୁ।",
        ["odia", "rc", "accuracy"],
    ),
    _mcq(
        "p3-odia-rc",
        "ଅନୁଚ୍ଛେଦ ପଢ଼ି ଉତ୍ତର ଦିଅ: 'ଚିଲିକା ହ୍ରଦ ହେଉଛି ଏସିଆର ସର୍ବବୃହତ୍ ଲୁଣିଜଳ ହ୍ରଦ। ଶୀତଋତୁରେ ସାଇବେରିଆ ଓ ମଧ୍ୟ ଏସିଆରୁ ଲକ୍ଷାଧିକ ବିଦେଶୀ ପକ୍ଷୀ ଏଠାକୁ ଆଗମନ କରନ୍ତି। ନଳବଣ ପକ୍ଷୀ ଅଭୟାରଣ୍ୟ ଓ ବିରଳ ଇରାୱାଡ଼ି ଡଲଫିନ୍ ଏହାର ଜୈବବିବିଧତାକୁ ସମୃଦ୍ଧ କରିଛନ୍ତି।' — ଏହି ଅନୁଚ୍ଛେଦର ସର୍ବୋପଯୁକ୍ତ ଶୀର୍ଷକ କ'ଣ?",
        [
            "ଶୀତଋତୁର ପାଣିପାଗ",
            "ଚିଲିକା ହ୍ରଦର ପ୍ରାକୃତିକ ଓ ଜୈବିକ ସମୃଦ୍ଧି",
            "ସାଇବେରିଆର ଭୌଗୋଳିକ ଅବସ୍ଥିତି",
            "ଓଡ଼ିଶାର ପ୍ରାଚୀନ ମନ୍ଦିର",
        ],
        1,
        "ସମଗ୍ର ଅନୁଚ୍ଛେଦଟି ଚିଲିକା ହ୍ରଦର ବୈଶିଷ୍ଟ୍ୟ, ବିଦେଶୀ ପକ୍ଷୀଙ୍କ ଆଗମନ, ନଳବଣ ଅଭୟାରଣ୍ୟ ଓ ଇରାୱାଡ଼ି ଡଲଫିନ୍ ପରି ଜୈବବିବିଧତା ଉପରେ କେନ୍ଦ୍ରିତ।",
        ["odia", "rc", "mcq"],
    ),
]


_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts.seed_builders.shard_p3_pyqs import ENGLISH_PYQS, ODIA_PYQS

CARDS: list[dict[str, Any]] = _ENGLISH_CARDS + _ODIA_CARDS
PYQS: list[dict[str, Any]] = ENGLISH_PYQS + ODIA_PYQS

_ODIA_UNICODE_RE = re.compile(r"[\u0B00-\u0B7F]")


def _validate_shard() -> None:
    from backend.services.ingestion import IngestCard
    from backend.services.pyq_import import PyqIn
    from backend.utils import CLOZE_RE, content_hash

    expected_eng = set(ENGLISH_TOPICS)
    expected_odia = set(ODIA_TOPICS)
    expected_all = set(ALL_TOPICS)
    assert len(expected_all) == 17, f"Expected 17 Paper III topics, found {len(expected_all)}"

    starter_card_hashes: set[str] = set()
    starter_cards_path = _REPO_ROOT / "seeds" / "opsc_aso_cards.json"
    if starter_cards_path.exists():
        for item in json.loads(starter_cards_path.read_text(encoding="utf-8")):
            starter_card_hashes.add(
                content_hash(item["card_type"], item["front"], item.get("back", ""))
            )

    starter_pyq_hashes: set[str] = set()
    starter_pyqs_path = _REPO_ROOT / "seeds" / "opsc_aso_pyqs.json"
    if starter_pyqs_path.exists():
        for item in json.loads(starter_pyqs_path.read_text(encoding="utf-8")):
            starter_pyq_hashes.add(content_hash(item["question_text"], item["options"]))

    # Validate flashcards
    card_hashes: set[str] = set()
    card_topic_counts: Counter[str] = Counter()
    card_type_counts: Counter[str] = Counter()

    for idx, raw in enumerate(CARDS):
        model = IngestCard.model_validate(raw)
        tid = raw.get("topic_id")
        assert tid in expected_all, f"Card #{idx} has unexpected topic_id: {tid}"
        assert raw.get("is_current_affairs") is False, f"Card #{idx} must have is_current_affairs=False"
        assert len(raw.get("explanation", "").strip()) >= 35, f"Card #{idx} explanation too short"
        assert isinstance(raw.get("tags"), list) and len(raw["tags"]) >= 1, f"Card #{idx} missing tags"

        if model.card_type == "mcq":
            assert model.options is not None and len({o.strip() for o in model.options}) == 4, (
                f"MCQ card #{idx} must have 4 distinct options"
            )
            assert model.correct_option_index is not None and 0 <= model.correct_option_index <= 3
            assert model.back == model.options[model.correct_option_index], (
                f"MCQ card #{idx} back != options[correct_option_index]"
            )
        elif model.card_type == "cloze":
            assert CLOZE_RE.search(model.front), f"Cloze card #{idx} missing cloze deletion"

        if tid in expected_odia:
            combined = " ".join(
                [model.front, model.back, model.explanation] + (model.options or [])
            )
            assert _ODIA_UNICODE_RE.search(combined), (
                f"Odia card #{idx} ({tid}) missing Odia Unicode characters"
            )

        ch = content_hash(model.card_type, model.front, model.back)
        assert ch not in card_hashes, f"Duplicate internal card hash at index {idx}"
        assert ch not in starter_card_hashes, f"Card #{idx} duplicates starter opsc_aso_cards.json"
        card_hashes.add(ch)

        card_topic_counts[tid] += 1
        card_type_counts[model.card_type] += 1

    for tid in ALL_TOPICS:
        assert card_topic_counts[tid] >= 5, f"Topic {tid} has only {card_topic_counts[tid]} cards (need >= 5)"

    # Validate PYQs
    assert len(ENGLISH_PYQS) >= 100, f"Expected >= 100 English PYQs, got {len(ENGLISH_PYQS)}"
    assert len(ODIA_PYQS) >= 100, f"Expected >= 100 Odia PYQs, got {len(ODIA_PYQS)}"

    pyq_hashes: set[str] = set()
    pyq_topic_counts: Counter[str] = Counter()
    pyq_year_counts: Counter[int] = Counter()
    eng_idx_counts: Counter[int] = Counter()
    odia_idx_counts: Counter[int] = Counter()
    allowed_years = set(YEARS)

    for idx, raw in enumerate(PYQS):
        model = PyqIn.model_validate(raw)
        tid = raw.get("topic_id")
        assert tid in expected_all, f"PYQ #{idx} has unexpected topic_id: {tid}"
        assert model.paper_code == "paper_3", f"PYQ #{idx} paper_code must be paper_3"
        expected_subject = "English" if tid in expected_eng else "Odia"
        assert model.subject == expected_subject, (
            f"PYQ #{idx} subject mismatch: {model.subject!r} != {expected_subject!r}"
        )
        assert model.year in allowed_years, f"PYQ #{idx} year {model.year} not in {allowed_years}"
        assert model.source_note == SOURCE_NOTE, f"PYQ #{idx} unexpected source_note"
        assert len({o.strip() for o in model.options}) == 4, (
            f"PYQ #{idx} must have 4 distinct non-empty options"
        )
        assert 0 <= model.correct_option_index <= 3, f"PYQ #{idx} invalid correct_option_index"
        assert len(model.explanation.strip()) >= 35, f"PYQ #{idx} explanation < 35 chars"

        if tid in expected_odia:
            assert _ODIA_UNICODE_RE.search(model.question_text), (
                f"Odia PYQ #{idx} ({tid}) question_text missing Odia Unicode"
            )
            assert all(_ODIA_UNICODE_RE.search(opt) for opt in model.options), (
                f"Odia PYQ #{idx} ({tid}) option missing Odia Unicode"
            )
            assert _ODIA_UNICODE_RE.search(model.explanation), (
                f"Odia PYQ #{idx} ({tid}) explanation missing Odia Unicode"
            )
            odia_idx_counts[model.correct_option_index] += 1
        else:
            eng_idx_counts[model.correct_option_index] += 1

        ch = content_hash(model.question_text, model.options)
        assert ch not in pyq_hashes, f"Duplicate internal PYQ hash at index {idx}"
        assert ch not in starter_pyq_hashes, f"PYQ #{idx} duplicates starter opsc_aso_pyqs.json"
        pyq_hashes.add(ch)

        pyq_topic_counts[tid] += 1
        pyq_year_counts[model.year] += 1

    print("VALIDATION PASSED: shard_p3_lang.py (+ shard_p3_pyqs.py)")
    print(f"Total CARDS : {len(CARDS)} ({len(_ENGLISH_CARDS)} English + {len(_ODIA_CARDS)} Odia) | Types: {dict(card_type_counts)}")
    print(f"Total PYQS  : {len(PYQS)} ({len(ENGLISH_PYQS)} English + {len(ODIA_PYQS)} Odia) | Years: {dict(sorted(pyq_year_counts.items()))}")
    print(f"PYQ topics  : {dict(pyq_topic_counts)}")
    print(f"Answer index balance -> English: {dict(sorted(eng_idx_counts.items()))} | Odia: {dict(sorted(odia_idx_counts.items()))}")


if __name__ == "__main__":
    _validate_shard()
