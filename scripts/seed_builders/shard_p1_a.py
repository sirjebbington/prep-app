"""Verified OPSC ASO Paper I seed shard A (22 topics: History, Constitution, Geography, Governance, Institutions)."""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

PYQ_SOURCE_NOTE = "OPSC ASO Exam-Pattern Practice Question (Verified Answer Key)"

TOPIC_SUBJECT_MAP: dict[str, str] = {
    # History of British Rule & Freedom Struggle (6 topics)
    "p1-hist-europeans": "History of British Rule & Freedom Struggle",
    "p1-hist-reforms": "History of British Rule & Freedom Struggle",
    "p1-hist-1857": "History of British Rule & Freedom Struggle",
    "p1-hist-inc": "History of British Rule & Freedom Struggle",
    "p1-hist-gandhi": "History of British Rule & Freedom Struggle",
    "p1-hist-odisha-freedom": "History of British Rule & Freedom Struggle",
    # Indian Constitution (7 topics)
    "p1-polity-preamble": "Indian Constitution",
    "p1-polity-fr": "Indian Constitution",
    "p1-polity-exec": "Indian Constitution",
    "p1-polity-judiciary": "Indian Constitution",
    "p1-polity-pri": "Indian Constitution",
    "p1-polity-bodies": "Indian Constitution",
    "p1-polity-amend": "Indian Constitution",
    # Physical Geography (3 topics)
    "p1-geo-world": "Physical Geography",
    "p1-geo-india": "Physical Geography",
    "p1-geo-odisha": "Physical Geography",
    # Governance & Civil Services (3 topics)
    "p1-gov-pubad": "Governance & Civil Services",
    "p1-gov-civil": "Governance & Civil Services",
    "p1-gov-egov": "Governance & Civil Services",
    # National & International Institutions (3 topics)
    "p1-inst-un": "National & International Institutions",
    "p1-inst-intl": "National & International Institutions",
    "p1-inst-nat": "National & International Institutions",
}


CARDS: list[dict[str, Any]] = [
    # =========================================================================
    # 1. p1-hist-europeans (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-hist-europeans",
        "card_type": "basic",
        "front": "When and where did Vasco da Gama first land in India, and which Portuguese Governor later captured Goa?",
        "back": "Vasco da Gama landed at Calicut (Kozhikode, Kerala) on 20 May 1498 and was welcomed by King Zamorin. Afonso de Albuquerque captured Goa from the Sultan of Bijapur in 1510.",
        "explanation": "Francisco de Almeida (1505–1509) was the first Portuguese Governor in India and introduced the 'Blue Water Policy' to secure naval supremacy in the Indian Ocean.",
        "mnemonic_note": "Order of European arrival: P-D-E-D-F (Portuguese 1498, Dutch 1602/05, English 1600/08, Danes 1616, French 1664).",
        "is_current_affairs": False,
        "tags": ["modern-history", "europeans"],
    },
    {
        "topic_id": "p1-hist-europeans",
        "card_type": "cloze",
        "front": "The Battle of Plassey was fought on 23 June {{c1::1757::Year}} between Robert Clive and Nawab {{c2::Siraj-ud-Daulah::Nawab of Bengal}}, laying the foundation of British rule in Bengal.",
        "back": "1757, Siraj-ud-Daulah",
        "explanation": "Mir Jafar, commander-in-chief of Siraj-ud-Daulah's army, conspired with the English East India Company and was installed as puppet Nawab after the victory.",
        "is_current_affairs": False,
        "tags": ["modern-history", "plassey"],
    },
    {
        "topic_id": "p1-hist-europeans",
        "card_type": "mcq",
        "front": "Following the Battle of Buxar (1764), which treaty granted the East India Company the Diwani (revenue collection) rights of Bengal, Bihar, and Orissa?",
        "back": "Treaty of Allahabad (1765)",
        "options": [
            "Treaty of Alinagar (1757)",
            "Treaty of Allahabad (1765)",
            "Treaty of Salbai (1782)",
            "Treaty of Seringapatam (1792)",
        ],
        "correct_option_index": 1,
        "explanation": "Major Hector Munro defeated Mir Qasim, Shuja-ud-Daulah, and Mughal Emperor Shah Alam II at Buxar on 22 October 1764; Robert Clive then signed the Treaty of Allahabad (1765) securing Diwani rights.",
        "is_current_affairs": False,
        "tags": ["modern-history", "buxar"],
    },
    {
        "topic_id": "p1-hist-europeans",
        "card_type": "basic",
        "front": "What were the two landmark administrative changes introduced by the Regulating Act of 1773?",
        "back": "It elevated the Governor of Bengal to Governor-General of Bengal (first: Warren Hastings) and provided for a Supreme Court at Fort William, Calcutta (established in 1774 with Sir Elijah Impey as Chief Justice).",
        "explanation": "The Regulating Act of 1773 was the British Parliament's first step to regulate East India Company affairs in India; later, the Charter Act of 1833 created the office of Governor-General of India (Lord William Bentinck).",
        "is_current_affairs": False,
        "tags": ["modern-history", "british-acts"],
    },
    {
        "topic_id": "p1-hist-europeans",
        "card_type": "mcq",
        "front": "Who introduced the Permanent Settlement (Zamindari System) in Bengal, Bihar, and Orissa in 1793?",
        "back": "Lord Cornwallis",
        "options": [
            "Warren Hastings",
            "Lord Wellesley",
            "Lord Cornwallis",
            "Lord Dalhousie",
        ],
        "correct_option_index": 2,
        "explanation": "Lord Cornwallis introduced the Permanent Settlement in 1793 on the advice of Sir John Shore, fixing land revenue in perpetuity and making zamindars hereditary proprietors.",
        "mnemonic_note": "3 Expansion Policies: Cornwallis = Permanent Settlement (1793), Wellesley = Subsidiary Alliance (1798, Hyderabad 1st), Dalhousie = Doctrine of Lapse (1848, Satara 1st).",
        "is_current_affairs": False,
        "tags": ["modern-history", "land-revenue"],
    },
    # =========================================================================
    # 2. p1-hist-reforms (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-hist-reforms",
        "card_type": "basic",
        "front": "Who founded the Brahmo Samaj in 1828, and which Governor-General enacted the regulation abolishing Sati in 1829?",
        "back": "Raja Ram Mohan Roy founded the Brahmo Samaj (initially Brahmo Sabha) in August 1828 at Calcutta. Lord William Bentinck abolished Sati via Bengal Sati Regulation XVII on 4 December 1829.",
        "explanation": "Known as the 'Father of the Indian Renaissance', Raja Ram Mohan Roy earlier founded Atmiya Sabha (1815) and published the Bengali newspaper Samvad Kaumudi to campaign against Sati.",
        "is_current_affairs": False,
        "tags": ["modern-history", "reforms"],
    },
    {
        "topic_id": "p1-hist-reforms",
        "card_type": "cloze",
        "front": "Swami Dayananda Saraswati founded the {{c1::Arya Samaj::Organisation}} in Bombay in {{c2::1875::Year}}, giving the call 'Go Back to the Vedas'.",
        "back": "Arya Samaj, 1875",
        "explanation": "Dayananda Saraswati authored Satyarth Prakash, opposed idol worship and caste rigidity, and championed widow remarriage and Vedic education through the DAV movement.",
        "is_current_affairs": False,
        "tags": ["modern-history", "reforms"],
    },
    {
        "topic_id": "p1-hist-reforms",
        "card_type": "mcq",
        "front": "Who founded the Satyashodhak Samaj (Truth-Seekers' Society) in Pune in 1873 to fight caste oppression?",
        "back": "Jyotirao Phule",
        "options": [
            "Mahadev Govind Ranade",
            "Gopal Hari Deshmukh",
            "Jyotirao Phule",
            "Narayana Guru",
        ],
        "correct_option_index": 2,
        "explanation": "Mahatma Jyotirao Phule founded the Satyashodhak Samaj on 24 September 1873, authored Gulamgiri (1873), and pioneered girls' education alongside Savitribai Phule.",
        "is_current_affairs": False,
        "tags": ["modern-history", "reforms"],
    },
    {
        "topic_id": "p1-hist-reforms",
        "card_type": "basic",
        "front": "When and by whom was the Ramakrishna Mission established, and where is its headquarters located?",
        "back": "Swami Vivekananda established the Ramakrishna Mission on 1 May 1897, with its headquarters at Belur Math (Howrah, West Bengal).",
        "explanation": "Named after his guru Ramakrishna Paramahamsa, the Mission promotes social service ('service to humanity is service to God'). Vivekananda had earlier gained global acclaim at the 1893 Chicago Parliament of Religions.",
        "is_current_affairs": False,
        "tags": ["modern-history", "reforms"],
    },
    {
        "topic_id": "p1-hist-reforms",
        "card_type": "mcq",
        "front": "Whose relentless social campaign led to the passage of the Hindu Widows' Remarriage Act of 1856?",
        "back": "Ishwar Chandra Vidyasagar",
        "options": [
            "Ishwar Chandra Vidyasagar",
            "Keshab Chandra Sen",
            "Debendranath Tagore",
            "Sir Syed Ahmad Khan",
        ],
        "correct_option_index": 0,
        "explanation": "Principal of Sanskrit College in Calcutta, Ishwar Chandra Vidyasagar cited Vedic scriptures to legalise widow remarriage under Act XV of 1856 (drafted under Lord Dalhousie and enacted under Lord Canning). Sir Syed Ahmad Khan led the Aligarh Movement (MAO College, 1875).",
        "mnemonic_note": "Reforms timeline: 1828 Brahmo -> 1829 Sati -> 1856 Widow Act -> 1873 Satyashodhak -> 1875 Arya Samaj & MAO College -> 1897 Ramakrishna Mission.",
        "is_current_affairs": False,
        "tags": ["modern-history", "reforms"],
    },
    # =========================================================================
    # 3. p1-hist-1857 (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-hist-1857",
        "card_type": "cloze",
        "front": "On 29 March 1857, sepoy {{c1::Mangal Pandey::Sepoy}} of the 34th Bengal Native Infantry revolted at {{c2::Barrackpore::Cantonment}} against the greased Enfield rifle cartridges.",
        "back": "Mangal Pandey, Barrackpore",
        "explanation": "Mangal Pandey was executed on 8 April 1857; a month later, the full-scale Revolt of 1857 broke out at Meerut on 10 May 1857.",
        "is_current_affairs": False,
        "tags": ["modern-history", "revolt-1857"],
    },
    {
        "topic_id": "p1-hist-1857",
        "card_type": "basic",
        "front": "Where and on what exact date did the main Revolt of 1857 begin, and whom did the sepoys proclaim Emperor at Delhi?",
        "back": "It began at Meerut on 10 May 1857; the next day sepoys reached Delhi and proclaimed the ageing Mughal ruler Bahadur Shah II (Zafar) as Emperor of Hindustan.",
        "explanation": "Actual military leadership in Delhi was exercised by General Bakht Khan, who arrived from Bareilly with rebel troops.",
        "is_current_affairs": False,
        "tags": ["modern-history", "revolt-1857"],
    },
    {
        "topic_id": "p1-hist-1857",
        "card_type": "basic",
        "front": "Match the four iconic regional leaders of the Revolt of 1857 to their centres: Rani Lakshmibai, Kunwar Singh, Nana Saheb, and Begum Hazrat Mahal.",
        "back": "Rani Lakshmibai: Jhansi | Kunwar Singh: Jagdishpur/Arrah (Bihar) | Nana Saheb (with Tatya Tope): Kanpur | Begum Hazrat Mahal: Lucknow (Awadh).",
        "explanation": "Sir Hugh Rose captured Jhansi and praised Rani Lakshmibai as the bravest of the rebels, while Sir Colin Campbell recaptured Kanpur and Lucknow.",
        "mnemonic_note": "J-K-K-L: Jhansi (Lakshmibai), Kunwar (Bihar), Kanpur (Nana), Lucknow (Begum Hazrat Mahal).",
        "is_current_affairs": False,
        "tags": ["modern-history", "revolt-1857"],
    },
    {
        "topic_id": "p1-hist-1857",
        "card_type": "mcq",
        "front": "Who served as the Governor-General of India during the Revolt of 1857 and subsequently became the first Viceroy of India?",
        "back": "Lord Canning",
        "options": [
            "Lord Dalhousie",
            "Lord Elgin",
            "Lord Lawrence",
            "Lord Canning",
        ],
        "correct_option_index": 3,
        "explanation": "Lord Canning (1856–1862) held office during the 1857 Revolt and read Queen Victoria's Proclamation at Allahabad on 1 November 1858, becoming the first Viceroy under the Crown.",
        "is_current_affairs": False,
        "tags": ["modern-history", "revolt-1857"],
    },
    {
        "topic_id": "p1-hist-1857",
        "card_type": "mcq",
        "front": "Which British statute abolished the rule of the East India Company and transferred the governance of India directly to the British Crown?",
        "back": "Government of India Act, 1858",
        "options": [
            "Charter Act, 1853",
            "Government of India Act, 1858",
            "Indian Councils Act, 1861",
            "Indian Councils Act, 1892",
        ],
        "correct_option_index": 1,
        "explanation": "The Government of India Act, 1858 ended the dual system of Board of Control and Court of Directors, created the post of Secretary of State for India, and replaced Governor-General with Viceroy.",
        "is_current_affairs": False,
        "tags": ["modern-history", "revolt-1857"],
    },
    # =========================================================================
    # 4. p1-hist-inc (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-hist-inc",
        "card_type": "basic",
        "front": "Who propounded the 'Drain of Wealth' theory, and in which famous 1901 book did he present it?",
        "back": "Dadabhai Naoroji ('Grand Old Man of India') propounded the Drain of Wealth theory in his book 'Poverty and Un-British Rule in India' (1901).",
        "explanation": "Naoroji estimated India's first per capita income (₹20), became the first Indian elected to the British House of Commons (1892), and presided over the INC three times (1886, 1893, 1906).",
        "is_current_affairs": False,
        "tags": ["modern-history", "moderates"],
    },
    {
        "topic_id": "p1-hist-inc",
        "card_type": "mcq",
        "front": "At which session of the Indian National Congress did the historic split between Moderates and Extremists occur in 1907?",
        "back": "Surat Session (presided over by Rash Behari Ghosh)",
        "options": [
            "Calcutta Session (presided over by Dadabhai Naoroji)",
            "Surat Session (presided over by Rash Behari Ghosh)",
            "Banaras Session (presided over by G.K. Gokhale)",
            "Madras Session (presided over by Badruddin Tyabji)",
        ],
        "correct_option_index": 1,
        "explanation": "Disagreements over the scope of the Swadeshi and Boycott resolutions and the choice of Congress President led to the Surat Split of December 1907 under Rash Behari Ghosh.",
        "is_current_affairs": False,
        "tags": ["modern-history", "inc"],
    },
    {
        "topic_id": "p1-hist-inc",
        "card_type": "cloze",
        "front": "The Indian Councils Act of {{c1::1909::Year}}, popularly known as the {{c2::Morley-Minto::Reforms name}} Reforms, introduced separate electorates for Muslims in British India.",
        "back": "1909, Morley-Minto",
        "explanation": "Lord Morley was the Secretary of State for India and Lord Minto was the Viceroy (often called 'Father of Communal Electorate'). Satyendra Prasad Sinha became the first Indian in the Viceroy's Executive Council under this Act.",
        "is_current_affairs": False,
        "tags": ["modern-history", "british-acts"],
    },
    {
        "topic_id": "p1-hist-inc",
        "card_type": "basic",
        "front": "Who launched the two Home Rule Leagues in India in 1916, and where were their respective headquarters?",
        "back": "Bal Gangadhar Tilak launched the first Home Rule League in April 1916 (headquarters: Poona), and Annie Besant launched the All-India Home Rule League in September 1916 (headquarters: Adyar, Madras).",
        "explanation": "Modelled on the Irish Home Rule movement, both leagues demanded self-government within the British Empire; Tilak famously declared, 'Swaraj is my birthright and I shall have it.'",
        "is_current_affairs": False,
        "tags": ["modern-history", "home-rule"],
    },
    {
        "topic_id": "p1-hist-inc",
        "card_type": "mcq",
        "front": "Who presided over the historic 1916 Lucknow Session of the INC that achieved the Moderate–Extremist reunion and the Lucknow Pact?",
        "back": "Ambica Charan Mazumdar",
        "options": [
            "Ambica Charan Mazumdar",
            "Annie Besant",
            "Lala Lajpat Rai",
            "Madan Mohan Malaviya",
        ],
        "correct_option_index": 0,
        "explanation": "The 1916 Lucknow Session under Ambica Charan Mazumdar reunited the Moderates and Extremists after nine years and concluded the Lucknow Pact between the INC and the All-India Muslim League.",
        "mnemonic_note": "1907 Surat Split (Rash Behari Ghosh) -> 9 years later -> 1916 Lucknow Reunion (Ambica Charan Mazumdar).",
        "is_current_affairs": False,
        "tags": ["modern-history", "inc"],
    },
    # =========================================================================
    # 5. p1-hist-gandhi (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-hist-gandhi",
        "card_type": "mcq",
        "front": "Which 1917 movement in Bihar marked Mahatma Gandhi's first Civil Disobedience Satyagraha in India?",
        "back": "Champaran Satyagraha",
        "options": [
            "Kheda Satyagraha",
            "Ahmedabad Mill Strike",
            "Champaran Satyagraha",
            "Bardoli Satyagraha",
        ],
        "correct_option_index": 2,
        "explanation": "Invited by local peasant Raj Kumar Shukla, Gandhi fought the oppressive tinkathia system forcing farmers to grow indigo on 3/20th of their land, followed by Ahmedabad (1918) and Kheda (1918).",
        "mnemonic_note": "CAK (1917–18): Champaran (Civil Disobedience) -> Ahmedabad (Hunger Strike) -> Kheda (Non-Cooperation).",
        "is_current_affairs": False,
        "tags": ["modern-history", "gandhian-era"],
    },
    {
        "topic_id": "p1-hist-gandhi",
        "card_type": "cloze",
        "front": "Mahatma Gandhi suspended the Non-Cooperation Movement (launched in 1920) after the violent {{c1::Chauri Chaura::Place}} incident in Gorakhpur district in February {{c2::1922::Year}}.",
        "back": "Chauri Chaura, 1922",
        "explanation": "After an angry mob burnt a police station killing 22 policemen on 4 February 1922, Gandhi halted the movement through the Bardoli Resolution (12 February 1922) to uphold non-violence.",
        "is_current_affairs": False,
        "tags": ["modern-history", "gandhian-era"],
    },
    {
        "topic_id": "p1-hist-gandhi",
        "card_type": "basic",
        "front": "What historic resolution was passed at the Lahore Session of the INC in December 1929, and who presided over it?",
        "back": "The 'Purna Swaraj' (Complete Independence) resolution was passed under the presidency of Jawaharlal Nehru; the tricolour was unfurled on the banks of the Ravi River on 31 December 1929 and 26 January 1930 was fixed as Independence Day.",
        "explanation": "India's Constitution was later brought into full force on 26 January 1950 specifically to commemorate this 1930 Purna Swaraj Day.",
        "is_current_affairs": False,
        "tags": ["modern-history", "gandhian-era"],
    },
    {
        "topic_id": "p1-hist-gandhi",
        "card_type": "cloze",
        "front": "The {{c1::Poona Pact::Agreement}} (24 September 1932) was signed at Yerwada Jail to modify the British Communal Award, replacing separate electorates for Depressed Classes with {{c2::joint electorates and reserved seats::Electoral mechanism}}.",
        "back": "Poona Pact, joint electorates and reserved seats",
        "explanation": "Signed by Dr. B.R. Ambedkar and Madan Mohan Malaviya (representing Gandhi during his fast), it increased provincial reserved seats for Depressed Classes from 71 to 148. Earlier, the Gandhi-Irwin Pact (5 March 1931) led to INC's participation in the Second Round Table Conference.",
        "is_current_affairs": False,
        "tags": ["modern-history", "gandhian-era"],
    },
    {
        "topic_id": "p1-hist-gandhi",
        "card_type": "mcq",
        "front": "Which three British Cabinet Ministers comprised the Cabinet Mission of 1946 that proposed India's Constituent Assembly?",
        "back": "Lord Pethick-Lawrence, Sir Stafford Cripps, and A.V. Alexander",
        "options": [
            "Lord Pethick-Lawrence, Sir Stafford Cripps, and A.V. Alexander",
            "Lord Mountbatten, Clement Attlee, and Sir John Simon",
            "Sir Stafford Cripps, Lord Linlithgow, and Lord Wavell",
            "Lord Pethick-Lawrence, Lord Wavell, and Cyril Radcliffe",
        ],
        "correct_option_index": 0,
        "explanation": "Sent by PM Clement Attlee in March 1946, the Cabinet Mission rejected a sovereign Pakistan and proposed a three-tier Union and the Constituent Assembly. Later, the Mountbatten Plan (3 June 1947) and Indian Independence Act (18 July 1947) enacted Partition and Independence.",
        "mnemonic_note": "Cabinet Mission 1946 = P-A-S (Pethick-Lawrence, Alexander, Stafford Cripps).",
        "is_current_affairs": False,
        "tags": ["modern-history", "independence"],
    },
    # =========================================================================
    # 6. p1-hist-odisha-freedom (6 cards)
    # =========================================================================
    {
        "topic_id": "p1-hist-odisha-freedom",
        "card_type": "basic",
        "front": "Why is Jayee Rajguru (Jayakrushna Rajguru Mahapatra) revered as Odisha's first martyr against British rule?",
        "back": "As royal preceptor and regent of minor King Mukunda Deva II of Khordha, he led early armed resistance against British occupation in 1804 and was executed by the British on 6 December 1806 at Baghitota, Medinipur.",
        "explanation": "Jayee Rajguru's martyrdom predated both the 1817 Paika Rebellion and the 1857 Revolt by decades, inspiring subsequent anti-colonial uprisings in Odisha.",
        "is_current_affairs": False,
        "tags": ["odisha-history", "freedom-struggle"],
    },
    {
        "topic_id": "p1-hist-odisha-freedom",
        "card_type": "mcq",
        "front": "Veer Surendra Sai led a prolonged guerrilla resistance against British rule in which region of Odisha, and where did he spend his final years in captivity?",
        "back": "Sambalpur; imprisoned at Asirgarh Fort",
        "options": [
            "Khordha; imprisoned at Andaman Cellular Jail",
            "Sambalpur; imprisoned at Asirgarh Fort",
            "Mayurbhanj; imprisoned at Hazaribagh Jail",
            "Koraput; imprisoned at Berhampur Jail",
        ],
        "correct_option_index": 1,
        "explanation": "Contesting British interference and the 1849 Doctrine of Lapse annexation of Sambalpur, Veer Surendra Sai fought intensely during 1857–1864 before being jailed at Asirgarh Fort (Madhya Pradesh), where he died in 1884.",
        "is_current_affairs": False,
        "tags": ["odisha-history", "freedom-struggle"],
    },
    {
        "topic_id": "p1-hist-odisha-freedom",
        "card_type": "basic",
        "front": "Name the open-air national school (1909) and the influential Odia newspaper (1919) founded by Utkalmani Gopabandhu Das.",
        "back": "Satyabadi Bana Vidyalaya (founded in 1909 at Sakhigopal, Puri) and the Odia newspaper 'The Samaja' (founded on 4 October 1919).",
        "explanation": "Gopabandhu Das also served as the first President of the Utkal Pradesh Congress Committee (1921) and worked alongside the Panchasakha (Acharya Harihar, Nilakantha Das, Godabarisha Mishra, Krupasindhu Mishra).",
        "is_current_affairs": False,
        "tags": ["odisha-history", "gopabandhu"],
    },
    {
        "topic_id": "p1-hist-odisha-freedom",
        "card_type": "cloze",
        "front": "In Odisha, the 1930 Salt Satyagraha was centred at {{c1::Inchudi::Village}} in {{c2::Balasore::District}} district, led by Gopabandhu Choudhury, Acharya Harihar Das, and Rama Devi.",
        "back": "Inchudi, Balasore",
        "explanation": "Acharya Harihar Das broke the salt law at Inchudi on 13 April 1930; due to massive public and women's participation, Inchudi became the second-largest Salt Satyagraha site in India after Dandi.",
        "is_current_affairs": False,
        "tags": ["odisha-history", "salt-satyagraha"],
    },
    {
        "topic_id": "p1-hist-odisha-freedom",
        "card_type": "cloze",
        "front": "Twelve-year-old boatman {{c1::Baji Rout::Martyr}} of Dhenkanal was shot dead by British police on 11 October {{c2::1938::Year}} on the banks of the Brahmani River during the Prajamandal agitation.",
        "back": "Baji Rout, 1938",
        "explanation": "A member of the Banara Sena from Nilakanthapur village, Baji Rout refused to ferry armed British police across the river, earning recognition as India's youngest freedom martyr.",
        "is_current_affairs": False,
        "tags": ["odisha-history", "prajamandal"],
    },
    {
        "topic_id": "p1-hist-odisha-freedom",
        "card_type": "mcq",
        "front": "Which site in Bhadrak district of Odisha is revered as 'Rakta Tirtha' (Second Jallianwala Bagh) following the police firing on 28 September 1942 during the Quit India Movement?",
        "back": "Eram",
        "options": [
            "Eram",
            "Inchudi",
            "Mathili",
            "Kujang",
        ],
        "correct_option_index": 0,
        "explanation": "At Melana Padia in Eram (Basudevpur, Bhadrak), 29 peaceful protesters including Pari Bewa were killed in police firing on 28 September 1942. Meanwhile, tribal leader Laxman Nayak led the 1942 Quit India protest at Mathili (Koraput) and was hanged on 29 March 1943.",
        "mnemonic_note": "Odisha Martyr Dates: 1806 Jayee Rajguru | 1817 Paika | 1930 Inchudi | 1938 Baji Rout | 1942 Eram (28 Sep) & Laxman Nayak (hanged 1943).",
        "is_current_affairs": False,
        "tags": ["odisha-history", "quit-india"],
    },
    # =========================================================================
    # 7. p1-polity-preamble (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-polity-preamble",
        "card_type": "basic",
        "front": "When did the Constituent Assembly of India hold its first sitting, and who served as its temporary and permanent Presidents?",
        "back": "First sitting: 9 December 1946 (New Delhi). Temporary President: Dr. Sachchidananda Sinha. Permanent President (elected 11 December 1946): Dr. Rajendra Prasad.",
        "explanation": "On 13 December 1946, Jawaharlal Nehru moved the historic 'Objective Resolution' (adopted 22 January 1947), which later formed the philosophical foundation of the Preamble.",
        "is_current_affairs": False,
        "tags": ["polity", "constituent-assembly"],
    },
    {
        "topic_id": "p1-polity-preamble",
        "card_type": "cloze",
        "front": "The 7-member Drafting Committee chaired by {{c1::Dr. B.R. Ambedkar::Chairman}} was set up on 29 August 1947, and the Constitution was adopted on {{c2::26 November 1949::Date}}.",
        "back": "Dr. B.R. Ambedkar, 26 November 1949",
        "explanation": "26 November is celebrated as Constitution Day (Samvidhan Divas), while full enforcement took place on 26 January 1950 (Republic Day). Sir B.N. Rau served as the Constitutional Advisor.",
        "is_current_affairs": False,
        "tags": ["polity", "constituent-assembly"],
    },
    {
        "topic_id": "p1-polity-preamble",
        "card_type": "mcq",
        "front": "Which three words were inserted into the Preamble of the Indian Constitution by the 42nd Constitutional Amendment Act of 1976?",
        "back": "Socialist, Secular, and Integrity",
        "options": [
            "Sovereign, Democratic, and Republic",
            "Socialist, Secular, and Integrity",
            "Justice, Liberty, and Fraternity",
            "Federal, Secular, and Unity",
        ],
        "correct_option_index": 1,
        "explanation": "The 42nd Amendment Act (1976) is the only amendment ever made to the Preamble, changing 'Sovereign Democratic Republic' to 'Sovereign Socialist Secular Democratic Republic' and 'unity of the Nation' to 'unity and integrity of the Nation'.",
        "mnemonic_note": "42nd Amendment Preamble words = SSI (Socialist, Secular, Integrity).",
        "is_current_affairs": False,
        "tags": ["polity", "preamble"],
    },
    {
        "topic_id": "p1-polity-preamble",
        "card_type": "mcq",
        "front": "In which landmark 1973 judgment did a 13-judge Supreme Court bench propound the 'Basic Structure' doctrine and affirm that the Preamble is part of the Constitution?",
        "back": "Kesavananda Bharati v. State of Kerala (1973)",
        "options": [
            "Berubari Union Case (1960)",
            "Golaknath v. State of Punjab (1967)",
            "Kesavananda Bharati v. State of Kerala (1973)",
            "S.R. Bommai v. Union of India (1994)",
        ],
        "correct_option_index": 2,
        "explanation": "Overruling Berubari Union (1960) on the status of the Preamble, Kesavananda Bharati (1973) held by a 7–6 majority that Parliament may amend the Constitution under Article 368 but cannot alter its Basic Structure.",
        "is_current_affairs": False,
        "tags": ["polity", "preamble", "basic-structure"],
    },
    {
        "topic_id": "p1-polity-preamble",
        "card_type": "basic",
        "front": "List the key constitutional features India borrowed from the UK, USA, Ireland, Canada, and Australia.",
        "back": "UK: Parliamentary system, Rule of Law, Single Citizenship | USA: Fundamental Rights, Judicial Review | Ireland: DPSP | Canada: Federation with strong Centre, residuary powers | Australia: Concurrent List, Joint Sitting.",
        "explanation": "Additional sources include USSR (Fundamental Duties), France (Republic; Liberty, Equality, Fraternity), Germany/Weimar (suspension of FR during Emergency), and South Africa (amendment procedure).",
        "mnemonic_note": "Borrowing quick-map: UK = Parliament/Writs, US = FR/Review, Ireland = DPSP, Canada = Strong Centre, Australia = Concurrent.",
        "is_current_affairs": False,
        "tags": ["polity", "borrowed-features"],
    },
    # =========================================================================
    # 8. p1-polity-fr (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-polity-fr",
        "card_type": "basic",
        "front": "Summarize the protections guaranteed by Fundamental Rights Articles 14, 15, 16, and 19 of the Indian Constitution.",
        "back": "Art 14: Equality before law & equal protection of laws | Art 15: No discrimination on religion, race, caste, sex, or place of birth | Art 16: Equal opportunity in public employment | Art 19: Six fundamental freedoms (speech, assembly, association, movement, residence, profession).",
        "explanation": "Articles 15, 16, 19, 29, and 30 are available exclusively to Indian citizens, whereas Article 14 and Article 21 apply to both citizens and non-citizens.",
        "is_current_affairs": False,
        "tags": ["polity", "fundamental-rights"],
    },
    {
        "topic_id": "p1-polity-fr",
        "card_type": "mcq",
        "front": "Which Constitutional Amendment inserted Article 21A (Right to Free and Compulsory Education for children aged 6–14) and the 11th Fundamental Duty under Article 51A(k)?",
        "back": "86th Constitutional Amendment Act, 2002",
        "options": [
            "42nd Constitutional Amendment Act, 1976",
            "44th Constitutional Amendment Act, 1978",
            "86th Constitutional Amendment Act, 2002",
            "97th Constitutional Amendment Act, 2011",
        ],
        "correct_option_index": 2,
        "explanation": "The 86th Amendment Act (2002) made elementary education (6–14 years) a Fundamental Right under Article 21A, modified Article 45 (early childhood care below 6), and added the 11th Fundamental Duty under Article 51A(k).",
        "is_current_affairs": False,
        "tags": ["polity", "fundamental-rights", "fundamental-duties"],
    },
    {
        "topic_id": "p1-polity-fr",
        "card_type": "basic",
        "front": "What do Articles 23, 24, and 25 of the Indian Constitution guarantee?",
        "back": "Art 23: Prohibits human trafficking, begar, and forced labour | Art 24: Prohibits employment of children below 14 years in factories, mines, or hazardous work | Art 25: Freedom of conscience and right to freely profess, practice, and propagate religion.",
        "explanation": "Articles 23–24 constitute the Right against Exploitation, while Articles 25–28 guarantee the Right to Freedom of Religion. Note that Articles 20 and 21 can never be suspended even during a National Emergency.",
        "is_current_affairs": False,
        "tags": ["polity", "fundamental-rights"],
    },
    {
        "topic_id": "p1-polity-fr",
        "card_type": "cloze",
        "front": "The Right to Property was deleted from the list of Fundamental Rights by the {{c1::44th::Amendment}} Amendment Act (1978) and made a legal/constitutional right under Article {{c2::300A::Article}} in Part XII.",
        "back": "44th, 300A",
        "explanation": "The 44th Amendment repealed Articles 19(1)(f) and 31, reducing the number of Fundamental Rights from seven to six; under Article 300A, no person shall be deprived of property save by authority of law.",
        "is_current_affairs": False,
        "tags": ["polity", "fundamental-rights"],
    },
    {
        "topic_id": "p1-polity-fr",
        "card_type": "mcq",
        "front": "In Part IV (Directive Principles of State Policy, borrowed from Ireland), which pair of Articles corresponds to 'Village Panchayats', 'Uniform Civil Code', and 'Separation of Judiciary from Executive'?",
        "back": "Articles 40, 44, and 50",
        "options": [
            "Articles 38, 42, and 48",
            "Articles 40, 44, and 50",
            "Articles 39, 45, and 51",
            "Articles 41, 46, and 49",
        ],
        "correct_option_index": 1,
        "explanation": "DPSP (Articles 36–51) are non-justiciable under Article 37 yet fundamental in governance: Article 40 directs Village Panchayats, Article 44 directs a Uniform Civil Code, and Article 50 mandates separation of Judiciary from Executive.",
        "mnemonic_note": "High-yield DPSP digits: 40 = Panchayat (4 corners of village), 44 = Uniform Civil Code (two identical 4s), 50 = 50-50 split of Judiciary & Executive.",
        "is_current_affairs": False,
        "tags": ["polity", "dpsp"],
    },
    # =========================================================================
    # 9. p1-polity-exec (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-polity-exec",
        "card_type": "basic",
        "front": "State the Constitutional Articles governing the President's Office, Impeachment, Pardoning Power, and Ordinance-making Power.",
        "back": "Article 52 (Office of President), Article 61 (Impeachment for 'violation of the Constitution'), Article 72 (Pardoning powers), and Article 123 (Ordinance-making power).",
        "explanation": "Impeachment requires a special majority of two-thirds of the total membership of each House. An ordinance under Article 123 ceases to operate six weeks after Parliament reassembles unless approved.",
        "mnemonic_note": "Ordinance digit swap: President = Article 123; Governor = Article 213.",
        "is_current_affairs": False,
        "tags": ["polity", "president"],
    },
    {
        "topic_id": "p1-polity-exec",
        "card_type": "mcq",
        "front": "Under Article 110 of the Constitution, who holds the final authority to certify whether a Bill is a Money Bill, and within how many days must the Rajya Sabha return it?",
        "back": "Speaker of the Lok Sabha; 14 days",
        "options": [
            "President of India; 30 days",
            "Finance Minister; 14 days",
            "Speaker of the Lok Sabha; 14 days",
            "Chairman of the Rajya Sabha; 21 days",
        ],
        "correct_option_index": 2,
        "explanation": "A Money Bill can be introduced only in the Lok Sabha with the President's prior recommendation; the Speaker's decision is final, Rajya Sabha cannot amend or reject it beyond 14 days, and no joint sitting is permitted.",
        "is_current_affairs": False,
        "tags": ["polity", "parliament"],
    },
    {
        "topic_id": "p1-polity-exec",
        "card_type": "cloze",
        "front": "Under Article {{c1::108::Article}}, a Joint Sitting of both Houses of Parliament is summoned by the {{c2::President::Authority}} and presided over by the Speaker of the Lok Sabha.",
        "back": "108, President",
        "explanation": "Joint sittings resolve deadlocks on ordinary bills only (never Money Bills or Constitutional Amendment Bills). Under Article 118(4), the Vice-President/Chairman of Rajya Sabha never presides over a joint sitting.",
        "is_current_affairs": False,
        "tags": ["polity", "parliament"],
    },
    {
        "topic_id": "p1-polity-exec",
        "card_type": "basic",
        "front": "Contrast the Governor's Articles 153, 161, and 213 with the President's powers, noting one key limitation on the Governor's pardoning power.",
        "back": "Art 153 provides for a Governor for each State (same person can be Governor of two or more states since 7th Amendment, 1956), Art 161 grants pardoning power, and Art 213 grants ordinance power. Unlike the President, a Governor cannot pardon a death sentence or a court-martial sentence.",
        "explanation": "A Governor is appointed by the President (Article 155) and holds office during the pleasure of the President (Article 156); minimum qualifying age is 35 years.",
        "is_current_affairs": False,
        "tags": ["polity", "governor"],
    },
    {
        "topic_id": "p1-polity-exec",
        "card_type": "mcq",
        "front": "How many elected seats does the Odisha Legislative Assembly (Vidhan Sabha) have, and how many MPs does Odisha send to the Lok Sabha and Rajya Sabha respectively?",
        "back": "147 Vidhan Sabha, 21 Lok Sabha, 10 Rajya Sabha",
        "options": [
            "140 Vidhan Sabha, 20 Lok Sabha, 10 Rajya Sabha",
            "147 Vidhan Sabha, 21 Lok Sabha, 10 Rajya Sabha",
            "147 Vidhan Sabha, 20 Lok Sabha, 12 Rajya Sabha",
            "154 Vidhan Sabha, 21 Lok Sabha, 11 Rajya Sabha",
        ],
        "correct_option_index": 1,
        "explanation": "Odisha has a unicameral legislature of 147 Vidhan Sabha constituencies (including 24 SC and 33 ST reserved seats), represented in Parliament by 21 Lok Sabha MPs and 10 Rajya Sabha MPs.",
        "mnemonic_note": "Odisha seats: 147 = 21 × 7 (21 LS × 7 = 147 Assembly), and 10 RS.",
        "is_current_affairs": False,
        "tags": ["polity", "odisha-polity"],
    },
    # =========================================================================
    # 10. p1-polity-judiciary (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-polity-judiciary",
        "card_type": "basic",
        "front": "Which Constitutional Article establishes the Supreme Court of India, when was it inaugurated, and what is the retirement age of its judges?",
        "back": "Article 124 establishes the Supreme Court of India. It was inaugurated on 28 January 1950 (with Justice H.J. Kania as first Chief Justice of India), and SC judges retire at age 65.",
        "explanation": "Supreme Court judges are appointed by the President after consultation under the collegium system and can be removed only on proved misbehaviour or incapacity via a special-majority parliamentary address under Article 124(4).",
        "is_current_affairs": False,
        "tags": ["polity", "judiciary"],
    },
    {
        "topic_id": "p1-polity-judiciary",
        "card_type": "cloze",
        "front": "Under Article {{c1::129::Article}}, the Supreme Court is a {{c2::Court of Record::Status}}, meaning its proceedings have perpetual evidentiary value and it has power to punish for contempt of itself.",
        "back": "129, Court of Record",
        "explanation": "Similarly, Article 215 declares every High Court to be a Court of Record with power to punish for contempt of itself.",
        "is_current_affairs": False,
        "tags": ["polity", "judiciary"],
    },
    {
        "topic_id": "p1-polity-judiciary",
        "card_type": "mcq",
        "front": "Under which Article of the Indian Constitution can the President seek the advisory opinion of the Supreme Court on a question of law or fact of public importance?",
        "back": "Article 143",
        "options": [
            "Article 131",
            "Article 136",
            "Article 141",
            "Article 143",
        ],
        "correct_option_index": 3,
        "explanation": "Article 143 confers Advisory Jurisdiction on the Supreme Court; its opinion is advisory and not legally binding on the President. Article 131 covers Original Jurisdiction, while Article 136 covers Special Leave Petitions.",
        "is_current_affairs": False,
        "tags": ["polity", "judiciary"],
    },
    {
        "topic_id": "p1-polity-judiciary",
        "card_type": "basic",
        "front": "Compare the writ jurisdiction of High Courts (Article 226) with that of the Supreme Court (Article 32), and state which Article provides for a High Court for each State.",
        "back": "Article 214 provides for a High Court for each State (judges retire at 62). High Court writ jurisdiction under Article 226 is wider than Article 32 because High Courts can issue writs for both Fundamental Rights and ordinary legal rights ('any other purpose').",
        "explanation": "Judicial Review—grounded in Articles 13, 32, and 226 and borrowed from the US Constitution—empowers both the SC and HCs to strike down unconstitutional laws and is part of the Basic Structure.",
        "is_current_affairs": False,
        "tags": ["polity", "judiciary"],
    },
    {
        "topic_id": "p1-polity-judiciary",
        "card_type": "mcq",
        "front": "On which date and at which city was the Orissa High Court formally established?",
        "back": "26 July 1948 at Cuttack",
        "options": [
            "1 April 1936 at Bhubaneswar",
            "26 July 1948 at Cuttack",
            "26 January 1950 at Cuttack",
            "15 August 1947 at Puri",
        ],
        "correct_option_index": 1,
        "explanation": "The Orissa High Court was formally inaugurated on 26 July 1948 at Cuttack under the Orissa High Court Order, 1948, with Justice Bira Kishore Ray sworn in as its first Chief Justice.",
        "is_current_affairs": False,
        "tags": ["polity", "odisha-polity", "judiciary"],
    },
    # =========================================================================
    # 11. p1-polity-pri (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-polity-pri",
        "card_type": "basic",
        "front": "Which 1957 committee recommended a three-tier Panchayati Raj system in India, and where was Panchayati Raj first inaugurated?",
        "back": "The Balwant Rai Mehta Committee (1957) recommended the 3-tier system (Gram Panchayat, Panchayat Samiti, Zila Parishad). It was first inaugurated at Nagaur district, Rajasthan on 2 October 1959 by PM Jawaharlal Nehru.",
        "explanation": "Andhra Pradesh became the second state to adopt Panchayati Raj later in October 1959. The Ashok Mehta Committee (1977) had later suggested a 2-tier model.",
        "is_current_affairs": False,
        "tags": ["polity", "panchayati-raj"],
    },
    {
        "topic_id": "p1-polity-pri",
        "card_type": "cloze",
        "front": "The 73rd Constitutional Amendment Act (1992) added Part IX and the {{c1::11th::Schedule}} Schedule with {{c2::29::Count}} functional subjects for Panchayats, coming into force on 24 April 1993.",
        "back": "11th, 29",
        "explanation": "24 April is observed annually as National Panchayati Raj Day. Article 243D mandates at least one-third reservation of seats for women in Panchayats (Odisha provides 50%).",
        "mnemonic_note": "Local Bodies pair: 73rd -> Part IX -> 11th Schedule -> 29 subjects (Panchayats); 74th -> Part IX-A -> 12th Schedule -> 18 subjects (Municipalities).",
        "is_current_affairs": False,
        "tags": ["polity", "panchayati-raj"],
    },
    {
        "topic_id": "p1-polity-pri",
        "card_type": "mcq",
        "front": "How many functional items are listed in the Twelfth Schedule of the Constitution added by the 74th Constitutional Amendment Act, 1992 for Urban Local Bodies?",
        "back": "18 subjects",
        "options": [
            "14 subjects",
            "18 subjects",
            "22 subjects",
            "29 subjects",
        ],
        "correct_option_index": 1,
        "explanation": "The 74th Amendment Act (1992) added Part IX-A (Articles 243P–243ZG) and the 12th Schedule containing 18 municipal subjects, establishing Nagar Panchayats, Municipal Councils, and Municipal Corporations.",
        "is_current_affairs": False,
        "tags": ["polity", "local-bodies"],
    },
    {
        "topic_id": "p1-polity-pri",
        "card_type": "basic",
        "front": "Distinguish between Article 243A (Gram Sabha) and Article 243K (State Election Commission) under Part IX of the Constitution.",
        "back": "Article 243A provides for the Gram Sabha—a body consisting of all persons registered in the electoral rolls of a village. Article 243K establishes an independent State Election Commission to conduct Panchayat (and Municipality under 243ZA) elections.",
        "explanation": "The Election Commission of India (Article 324) does NOT conduct Panchayat or Municipal elections; that responsibility belongs solely to the State Election Commission.",
        "is_current_affairs": False,
        "tags": ["polity", "panchayati-raj"],
    },
    {
        "topic_id": "p1-polity-pri",
        "card_type": "mcq",
        "front": "The PESA Act of 1996 extends the provisions of Part IX (Panchayats) with modifications to tribal areas listed under which Schedule of the Constitution?",
        "back": "Fifth Schedule",
        "options": [
            "Fourth Schedule",
            "Fifth Schedule",
            "Sixth Schedule",
            "Ninth Schedule",
        ],
        "correct_option_index": 1,
        "explanation": "Enacted on the recommendations of the Bhuria Committee, PESA 1996 applies to Fifth Schedule areas across 10 states (including Odisha), empowering Gram Sabhas over minor forest produce, land alienation, and local resources.",
        "is_current_affairs": False,
        "tags": ["polity", "panchayati-raj", "pesa"],
    },
    # =========================================================================
    # 12. p1-polity-bodies (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-polity-bodies",
        "card_type": "mcq",
        "front": "Under Article 324 of the Constitution, the Election Commission of India conducts elections to all of the following EXCEPT:",
        "back": "Panchayats and Municipalities",
        "options": [
            "Parliament (Lok Sabha and Rajya Sabha)",
            "State Legislative Assemblies and Councils",
            "Offices of President and Vice-President",
            "Panchayats and Municipalities",
        ],
        "correct_option_index": 3,
        "explanation": "The ECI (established 25 January 1950; first CEC Sukumar Sen) conducts Union, State Legislature, Presidential, and Vice-Presidential elections, whereas State Election Commissions (Article 243K/243ZA) conduct local body elections.",
        "is_current_affairs": False,
        "tags": ["polity", "constitutional-bodies"],
    },
    {
        "topic_id": "p1-polity-bodies",
        "card_type": "cloze",
        "front": "The Comptroller and Auditor General of India (CAG), established under Article {{c1::148::Article}}, holds office for {{c2::6 years or until age 65::Tenure}}, whichever is earlier.",
        "back": "148, 6 years or until age 65",
        "explanation": "Called the guardian of the public purse by Dr. B.R. Ambedkar, the CAG is removed in the same manner as a Supreme Court judge and submits audit reports to the President/Governor under Article 151.",
        "is_current_affairs": False,
        "tags": ["polity", "constitutional-bodies"],
    },
    {
        "topic_id": "p1-polity-bodies",
        "card_type": "basic",
        "front": "Which Constitutional Articles provide for the Attorney General of India and the Advocate General of a State, and what special parliamentary privilege does the Attorney General enjoy?",
        "back": "Attorney General of India: Article 76 (highest law officer of the Union). Advocate General of a State: Article 165 (highest law officer of the State). Under Article 88, the Attorney General can speak and participate in proceedings of both Houses of Parliament without the right to vote.",
        "explanation": "The Attorney General must be qualified to be appointed a Judge of the Supreme Court and holds office during the pleasure of the President; similarly, the Advocate General must be qualified to be a High Court Judge.",
        "is_current_affairs": False,
        "tags": ["polity", "constitutional-bodies"],
    },
    {
        "topic_id": "p1-polity-bodies",
        "card_type": "mcq",
        "front": "Under Article 279A (inserted by the 101st Amendment Act, 2016), what weighted voting majority is required for a decision in the GST Council?",
        "back": "Three-fourths (3/4) majority of weighted votes (Centre 1/3 weight, States 2/3 weight)",
        "options": [
            "Simple majority of members present and voting",
            "Two-thirds (2/3) majority with equal weight for Centre and States",
            "Three-fourths (3/4) majority of weighted votes (Centre 1/3 weight, States 2/3 weight)",
            "Unanimous approval of all State Finance Ministers",
        ],
        "correct_option_index": 2,
        "explanation": "Chaired by the Union Finance Minister, the GST Council requires a 50% quorum and a 3/4th weighted majority where the Centre has 1/3rd weightage and all States collectively hold 2/3rd weightage.",
        "is_current_affairs": False,
        "tags": ["polity", "gst-council"],
    },
    {
        "topic_id": "p1-polity-bodies",
        "card_type": "basic",
        "front": "State the Constitutional Articles for the National Commissions for Scheduled Castes (NCSC), Scheduled Tribes (NCST), and Backward Classes (NCBC), along with the amendments that created NCST and NCBC.",
        "back": "NCSC: Article 338 | NCST: Article 338A (bifurcated by the 89th Amendment Act, 2003) | NCBC: Article 338B (given constitutional status by the 102nd Amendment Act, 2018).",
        "explanation": "All three are multi-member constitutional bodies appointed by the President by warrant under his hand and seal to investigate and monitor constitutional safeguards.",
        "mnemonic_note": "338 Trio: 338 = SC, 338A = ST (89th Amend), 338B = BC (102nd Amend).",
        "is_current_affairs": False,
        "tags": ["polity", "constitutional-bodies"],
    },
    # =========================================================================
    # 13. p1-polity-amend (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-polity-amend",
        "card_type": "basic",
        "front": "Outline the key procedural rules for amending the Indian Constitution under Article 368 (Part XX).",
        "back": "An Amendment Bill can be introduced in either House of Parliament (not State Legislatures), needs no prior Presidential consent, requires a special majority (plus ratification by half the States for federal provisions), allows NO joint sitting, and the President must give assent (24th Amendment, 1971).",
        "explanation": "India's constitutional amendment procedure is borrowed from South Africa and blends rigidity with flexibility, subject to the Basic Structure limit.",
        "is_current_affairs": False,
        "tags": ["polity", "amendments"],
    },
    {
        "topic_id": "p1-polity-amend",
        "card_type": "cloze",
        "front": "Part XVIII provides three Emergencies: National Emergency under Article {{c1::352::Article}}, President's Rule under Article {{c2::356::Article}}, and Financial Emergency under Article {{c3::360::Article}}.",
        "back": "352, 356, 360",
        "explanation": "National Emergency has been proclaimed three times (1962, 1971, 1975); Financial Emergency (Article 360) has never been declared in India.",
        "mnemonic_note": "Emergency Ladder (+4 steps): 352 (National) -> +4 -> 356 (State/President's Rule) -> +4 -> 360 (Financial).",
        "is_current_affairs": False,
        "tags": ["polity", "emergency"],
    },
    {
        "topic_id": "p1-polity-amend",
        "card_type": "mcq",
        "front": "Which Constitutional Amendment replaced the phrase 'internal disturbance' with 'armed rebellion' as a ground for proclaiming a National Emergency under Article 352?",
        "back": "44th Constitutional Amendment Act, 1978",
        "options": [
            "42nd Constitutional Amendment Act, 1976",
            "44th Constitutional Amendment Act, 1978",
            "52nd Constitutional Amendment Act, 1985",
            "59th Constitutional Amendment Act, 1988",
        ],
        "correct_option_index": 1,
        "explanation": "The 44th Amendment Act (1978) introduced safeguards after the 1975 Emergency: replacing 'internal disturbance' with 'armed rebellion', requiring written Cabinet advice, and protecting Articles 20 and 21 from suspension.",
        "is_current_affairs": False,
        "tags": ["polity", "emergency", "amendments"],
    },
    {
        "topic_id": "p1-polity-amend",
        "card_type": "basic",
        "front": "What landmark reforms were introduced by the 52nd Amendment Act (1985) and the 61st Amendment Act (1988)?",
        "back": "52nd Amendment (1985) enacted the Anti-Defection Law and added the Tenth Schedule. 61st Amendment (1988, effective 1989) amended Article 326 to reduce the voting age from 21 to 18 years.",
        "explanation": "Under the Tenth Schedule, the Presiding Officer (Speaker/Chairman) decides disqualification questions, which are subject to judicial review as held in Kihoto Hollohan (1992).",
        "is_current_affairs": False,
        "tags": ["polity", "amendments"],
    },
    {
        "topic_id": "p1-polity-amend",
        "card_type": "mcq",
        "front": "What does the 106th Constitutional Amendment Act, 2023 (Nari Shakti Vandan Adhiniyam) provide for?",
        "back": "One-third (33%) reservation of seats for women in Lok Sabha, State Legislative Assemblies, and Delhi Assembly",
        "options": [
            "10% reservation for Economically Weaker Sections in jobs and education",
            "One-third (33%) reservation of seats for women in Lok Sabha, State Legislative Assemblies, and Delhi Assembly",
            "50% reservation for women in all Panchayati Raj Institutions",
            "Extension of SC/ST reservation in Lok Sabha for another 10 years",
        ],
        "correct_option_index": 1,
        "explanation": "Enacted in September 2023 (inserting Articles 330A, 332A, 334A), the 106th Amendment reserves 33% of seats for women for 15 years, taking effect after delimitation following the next census. (103rd = EWS; 104th = SC/ST extension).",
        "is_current_affairs": False,
        "tags": ["polity", "amendments"],
    },
    # =========================================================================
    # 14. p1-geo-world (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-geo-world",
        "card_type": "basic",
        "front": "Name the five layers of Earth's atmosphere from the surface upwards and specify where weather phenomena and the ozone layer occur.",
        "back": "Troposphere, Stratosphere, Mesosphere, Thermosphere (Ionosphere), and Exosphere. All weather phenomena occur in the Troposphere, while the protective Ozone Layer lies in the Stratosphere.",
        "explanation": "Temperature decreases with altitude in the Troposphere (~6.5°C per km), increases in the Stratosphere due to UV absorption by ozone, drops to its lowest in the Mesosphere (where meteors burn up), and the Ionosphere reflects radio waves.",
        "mnemonic_note": "Atmosphere layers bottom-up: 'Trust Me In The Exam' -> Troposphere, Stratosphere (S), Mesosphere, Thermosphere, Exosphere (or 'The Smart Man Takes Exams').",
        "is_current_affairs": False,
        "tags": ["geography", "atmosphere"],
    },
    {
        "topic_id": "p1-geo-world",
        "card_type": "cloze",
        "front": "The {{c1::Pacific Ring of Fire::Belt}} is a horseshoe-shaped zone of convergent/subduction tectonic plate boundaries accounting for about 75% of the world's active {{c2::volcanoes::Phenomenon}} and 90% of earthquakes.",
        "back": "Pacific Ring of Fire, volcanoes",
        "explanation": "Stretching roughly 40,000 km along the Pacific margins—including Japan, Indonesia, the Philippines, Chile, and Alaska—it is driven by the subduction of the Pacific and adjacent oceanic plates.",
        "is_current_affairs": False,
        "tags": ["geography", "tectonics"],
    },
    {
        "topic_id": "p1-geo-world",
        "card_type": "mcq",
        "front": "Which of the following is a COLD ocean current flowing northward along the western coast of South America?",
        "back": "Humboldt (Peru) Current",
        "options": [
            "Gulf Stream",
            "Kuroshio Current",
            "Humboldt (Peru) Current",
            "Brazil Current",
        ],
        "correct_option_index": 2,
        "explanation": "The cold Humboldt (Peru) Current cools coastal air and contributes to the aridity of the Atacama Desert, while the Gulf Stream (North Atlantic), Kuroshio (North Pacific), and Brazil Current are warm currents.",
        "is_current_affairs": False,
        "tags": ["geography", "ocean-currents"],
    },
    {
        "topic_id": "p1-geo-world",
        "card_type": "basic",
        "front": "Which is the world's longest river, and which is the deepest oceanic trench on Earth?",
        "back": "Longest river: The Nile (Africa, ~6,650 km, draining into the Mediterranean Sea). Deepest trench: The Mariana Trench in the western Pacific Ocean (Challenger Deep, ~11 km deep).",
        "explanation": "While the Nile is the longest river by length, the Amazon River in South America is the world's largest river by water discharge volume and drainage basin area.",
        "is_current_affairs": False,
        "tags": ["geography", "world-extremes"],
    },
    {
        "topic_id": "p1-geo-world",
        "card_type": "mcq",
        "front": "Which strategic waterway connects the Mediterranean Sea with the Atlantic Ocean and separates Europe (Spain) from Africa (Morocco)?",
        "back": "Strait of Gibraltar",
        "options": [
            "Strait of Malacca",
            "Strait of Gibraltar",
            "Strait of Hormuz",
            "Bering Strait",
        ],
        "correct_option_index": 1,
        "explanation": "Known as the 'Key to the Mediterranean', the Strait of Gibraltar links the Atlantic and Mediterranean. By contrast, Malacca links Andaman & South China Seas, and Hormuz links the Persian Gulf & Gulf of Oman.",
        "mnemonic_note": "3 Vital Straits: Gibraltar (Med–Atlantic), Hormuz (Persian Gulf oil), Malacca (Indian–South China Sea).",
        "is_current_affairs": False,
        "tags": ["geography", "straits"],
    },
    # =========================================================================
    # 15. p1-geo-india (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-geo-india",
        "card_type": "basic",
        "front": "Name the 8 Indian states crossed by the Tropic of Cancer (23°30'N) and the 5 states crossed by the Indian Standard Meridian (82°30'E).",
        "back": "Tropic of Cancer (8): Gujarat, Rajasthan, Madhya Pradesh, Chhattisgarh, Jharkhand, West Bengal, Tripura, Mizoram. IST Meridian 82°30'E (5): Uttar Pradesh, Madhya Pradesh, Chhattisgarh, Odisha, Andhra Pradesh.",
        "explanation": "Notice that Odisha is crossed by the Indian Standard Meridian (82°30'E, IST = UTC+5:30, passing near Mirzapur in UP), but NOT by the Tropic of Cancer.",
        "mnemonic_note": "IST 5 states = U-M-C-O-A (UP, MP, Chhattisgarh, Odisha, Andhra). Tropic of Cancer = 'GRam Chat Jhar West TriMi'.",
        "is_current_affairs": False,
        "tags": ["geography", "india-geography"],
    },
    {
        "topic_id": "p1-geo-india",
        "card_type": "mcq",
        "front": "Through which major Himalayan pass in Himachal Pradesh does the Sutlej River enter India from Tibet?",
        "back": "Shipki La",
        "options": [
            "Zoji La",
            "Nathu La",
            "Shipki La",
            "Jelep La",
        ],
        "correct_option_index": 2,
        "explanation": "Shipki La (Himachal Pradesh) is the entry corridor of the Sutlej River into India. Zoji La connects Srinagar to Leh (Ladakh), while Nathu La and Jelep La are located in Sikkim.",
        "is_current_affairs": False,
        "tags": ["geography", "passes"],
    },
    {
        "topic_id": "p1-geo-india",
        "card_type": "basic",
        "front": "Distinguish between the east-flowing and west-flowing Peninsular rivers of India, naming the longest river in each group.",
        "back": "East-flowing rivers (Godavari, Krishna, Mahanadi, Kaveri) drain into the Bay of Bengal and form deltas; Godavari ('Dakshin Ganga', ~1,465 km) is the longest. West-flowing rivers (Narmada, Tapi) flow through rift valleys into the Arabian Sea and form estuaries; Narmada (~1,312 km) is the longest.",
        "explanation": "The Western Ghats (Sahyadri—highest peak Anamudi, 2,695 m in Kerala) form the main water divide of Peninsular India, sloping steeply westwards and gently eastwards.",
        "is_current_affairs": False,
        "tags": ["geography", "rivers"],
    },
    {
        "topic_id": "p1-geo-india",
        "card_type": "cloze",
        "front": "Black soil of the Deccan Plateau—locally called {{c1::Regur::Local name}} soil—is formed from weathered basaltic lava, exhibits 'self-ploughing' cracks when dry, and is ideal for growing {{c2::cotton::Crop}}.",
        "back": "Regur, cotton",
        "explanation": "Rich in clay, iron, lime, and magnesium (but poor in nitrogen and humus), Regur soil retains moisture remarkably well and dominates Maharashtra, Gujarat, and western Madhya Pradesh.",
        "is_current_affairs": False,
        "tags": ["geography", "soils"],
    },
    {
        "topic_id": "p1-geo-india",
        "card_type": "mcq",
        "front": "Which Indian coastal region receives the bulk of its annual rainfall from the Retreating / Northeast Monsoon during October to December?",
        "back": "Coromandel Coast (Tamil Nadu)",
        "options": [
            "Konkan Coast (Maharashtra)",
            "Malabar Coast (Kerala)",
            "Coromandel Coast (Tamil Nadu)",
            "Kathiawar Coast (Gujarat)",
        ],
        "correct_option_index": 2,
        "explanation": "Tamil Nadu lies in the rain-shadow of the Western Ghats during the Southwest Monsoon (June–Sept); in October–December, Northeast trade winds pick up moisture over the Bay of Bengal and drench the Coromandel Coast.",
        "is_current_affairs": False,
        "tags": ["geography", "monsoon"],
    },
    # =========================================================================
    # 16. p1-geo-odisha (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-geo-odisha",
        "card_type": "basic",
        "front": "Why are Odisha's coastal plains called the 'Hexadeltaic Region', and how many districts and kilometres of coastline does Odisha have?",
        "back": "Odisha has 30 districts and a ~485 km Bay of Bengal coastline (across 6 coastal districts). Its coastal plain is called the 'Hexadeltaic Region' ('Gift of Six Rivers') formed by the deltas of Subarnarekha, Budhabalanga, Baitarani, Brahmani, Mahanadi, and Rushikulya.",
        "explanation": "Mayurbhanj is Odisha's largest district by area and Jagatsinghpur is the smallest. The 6 coastal districts north-to-south are Balasore, Bhadrak, Kendrapara, Jagatsinghpur, Puri, and Ganjam.",
        "mnemonic_note": "6 Coastal Rivers N→S: Su-Bu-Bai-Bra-Ma-Ru (Subarnarekha, Budhabalanga, Baitarani, Brahmani, Mahanadi, Rushikulya).",
        "is_current_affairs": False,
        "tags": ["odisha-geography", "coastal-plains"],
    },
    {
        "topic_id": "p1-geo-odisha",
        "card_type": "mcq",
        "front": "Which two rivers unite at Vedavyas near Rourkela (Sundargarh district) to form the Brahmani River, Odisha's second-largest river?",
        "back": "Sankh and South Koel",
        "options": [
            "Ib and Tel",
            "Sankh and South Koel",
            "Baitarani and Salandi",
            "Machkund and Kolab",
        ],
        "correct_option_index": 1,
        "explanation": "The Sankh and South Koel rivers from Jharkhand meet at Vedavyas to form the Brahmani River. Meanwhile, the Baitarani originates at Gonasika hills (Keonjhar) and the Rushikulya originates at Daringbadi hills (Kandhamal).",
        "is_current_affairs": False,
        "tags": ["odisha-geography", "rivers"],
    },
    {
        "topic_id": "p1-geo-odisha",
        "card_type": "cloze",
        "front": "In Odisha, the {{c1::Rengali::Dam}} Dam is built across the Brahmani River in Angul district, whereas the {{c2::Mandira::Dam}} Dam across the Sankh River supplies industrial water to Rourkela Steel Plant.",
        "back": "Rengali, Mandira",
        "explanation": "Other major river valley projects in Odisha include Upper Indravati (Indravati River, Kalahandi/Nabarangpur), Upper Kolab (Koraput), and Balimela (Sileru River, Malkangiri).",
        "is_current_affairs": False,
        "tags": ["odisha-geography", "dams"],
    },
    {
        "topic_id": "p1-geo-odisha",
        "card_type": "mcq",
        "front": "Mahendragiri, the second-highest mountain peak of Odisha (~1,501 m) in the Eastern Ghats, is situated in which district?",
        "back": "Gajapati",
        "options": [
            "Koraput",
            "Gajapati",
            "Mayurbhanj",
            "Kandhamal",
        ],
        "correct_option_index": 1,
        "explanation": "Mahendragiri (~1,501 m) lies in Paralakhemundi/Rayagada block of Gajapati district and is renowned for Eastern Ghats floral biodiversity and ancient Pandava shrines (second only to Deomali in Koraput).",
        "is_current_affairs": False,
        "tags": ["odisha-geography", "mountains"],
    },
    {
        "topic_id": "p1-geo-odisha",
        "card_type": "basic",
        "front": "State the rivers and districts associated with Odisha's two celebrated waterfalls: Barehipani and Duduma.",
        "back": "Barehipani Waterfall (~399 m, Odisha's highest waterfall): on the Budhabalanga River in Simlipal National Park, Mayurbhanj district. Duduma Waterfall (~175 m): on the Machkund River in Koraput district (Odisha–Andhra border).",
        "explanation": "Barehipani is a spectacular two-tiered plunge waterfall, while Duduma powers the historic Machkund Hydroelectric Project.",
        "is_current_affairs": False,
        "tags": ["odisha-geography", "waterfalls"],
    },
    # =========================================================================
    # 17. p1-gov-pubad (4 cards)
    # =========================================================================
    {
        "topic_id": "p1-gov-pubad",
        "card_type": "cloze",
        "front": "The famous management acronym {{c1::POSDCORB::Acronym}} was coined by {{c2::Luther Gulick::Thinker}} (1937) to summarize the seven core functions of a chief executive.",
        "back": "POSDCORB, Luther Gulick",
        "explanation": "POSDCORB stands for Planning, Organising, Staffing, Directing, Co-ordinating, Reporting, and Budgeting, introduced in 'Papers on the Science of Administration' (co-edited with Lyndall Urwick).",
        "mnemonic_note": "POSDCORB: Plan, Organise, Staff, Direct, Co-ordinate, Report, Budget.",
        "is_current_affairs": False,
        "tags": ["governance", "pub-admin"],
    },
    {
        "topic_id": "p1-gov-pubad",
        "card_type": "basic",
        "front": "On which type of authority did Max Weber base his 'Ideal-Type Bureaucracy', and what are its four core features?",
        "back": "Legal-Rational Authority. Core features: strict hierarchy of offices, clear division of labour, written rules and official records, and impersonal merit-based recruitment and career tenure.",
        "explanation": "German sociologist Max Weber distinguished three forms of legitimate authority: Traditional, Charismatic, and Legal-Rational—arguing that bureaucracy is the purest expression of legal-rational authority.",
        "is_current_affairs": False,
        "tags": ["governance", "pub-admin"],
    },
    {
        "topic_id": "p1-gov-pubad",
        "card_type": "basic",
        "front": "What is a Citizen's Charter, and what are the three core modules of India's Sevottam model of public service excellence?",
        "back": "A Citizen's Charter (originated UK 1991; adopted in India 1997) is a voluntary, non-justiciable commitment by a public agency on service standards and timelines. DARPG's Sevottam model (2006) integrates three modules: (1) Citizen's Charter, (2) Public Grievance Redressal, and (3) Service Delivery Capability.",
        "explanation": "The word 'Sevottam' combines 'Seva' (service) and 'Uttam' (excellence), operationalising Good Governance pillars such as transparency, responsiveness, and accountability.",
        "is_current_affairs": False,
        "tags": ["governance", "citizen-charter"],
    },
    {
        "topic_id": "p1-gov-pubad",
        "card_type": "mcq",
        "front": "In public finance and administration, what is the defining principle of Zero-Based Budgeting (ZBB) pioneered by Peter Pyhrr?",
        "back": "Every programme and expenditure must be justified afresh from a zero base in each budget cycle rather than using last year's allocation as a baseline",
        "options": [
            "Total government expenditure must equal zero fiscal deficit every financial year",
            "Every programme and expenditure must be justified afresh from a zero base in each budget cycle rather than using last year's allocation as a baseline",
            "Only capital expenditure is budgeted while revenue expenditure is automatically renewed",
            "All subsidies are automatically reduced to zero over a five-year plan period",
        ],
        "correct_option_index": 1,
        "explanation": "Developed by Peter Pyhrr in 1969 and adopted in India in the mid-1980s, ZBB eliminates incremental waste by requiring each department to evaluate decision packages from scratch.",
        "is_current_affairs": False,
        "tags": ["governance", "budgeting"],
    },
    # =========================================================================
    # 18. p1-gov-civil (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-gov-civil",
        "card_type": "mcq",
        "front": "Under Article 312 of the Constitution, Parliament can create a new All-India Service only after a resolution is passed by which body and with what majority?",
        "back": "Rajya Sabha, by not less than two-thirds of members present and voting",
        "options": [
            "Lok Sabha, by a simple majority",
            "Rajya Sabha, by not less than two-thirds of members present and voting",
            "Both Houses in a joint sitting, by absolute majority",
            "At least half of the State Legislative Assemblies",
        ],
        "correct_option_index": 1,
        "explanation": "Article 312 vests this exclusive federal safeguard in the Rajya Sabha. Currently India has three All-India Services: IAS, IPS, and the Indian Forest Service (IFoS, constituted in 1966).",
        "is_current_affairs": False,
        "tags": ["governance", "civil-services"],
    },
    {
        "topic_id": "p1-gov-civil",
        "card_type": "basic",
        "front": "What two constitutional safeguards does Article 311 provide to civil servants of the Union and the States?",
        "back": "(1) No civil servant can be dismissed or removed by an authority subordinate to the appointing authority; (2) No dismissal, removal, or reduction in rank without a formal inquiry informing them of charges and granting a reasonable opportunity of being heard.",
        "explanation": "Article 311 acts as a vital check against arbitrary political action under the 'doctrine of pleasure' (Article 310), though it does not apply to defence personnel.",
        "is_current_affairs": False,
        "tags": ["governance", "civil-services"],
    },
    {
        "topic_id": "p1-gov-civil",
        "card_type": "cloze",
        "front": "Under Article 316, the tenure of a State PSC (like OPSC) Chairman or member is {{c1::6 years or until age 62::State PSC tenure}}, whereas for UPSC it is {{c2::6 years or until age 65::UPSC tenure}}, whichever is earlier.",
        "back": "6 years or until age 62, 6 years or until age 65",
        "explanation": "The retirement age of State PSC members was raised from 60 to 62 by the 41st Amendment Act, 1976. At least half of the members of a Commission must have 10 years of government service.",
        "mnemonic_note": "Age limits mirror Judiciary: UPSC = 65 (like SC Judge); State PSC = 62 (like HC Judge).",
        "is_current_affairs": False,
        "tags": ["governance", "opsc", "civil-services"],
    },
    {
        "topic_id": "p1-gov-civil",
        "card_type": "mcq",
        "front": "Under Article 317, who has the constitutional power to REMOVE the Chairman or a member of a State Public Service Commission (such as OPSC) on grounds of misbehaviour?",
        "back": "The President of India (after a Supreme Court inquiry)",
        "options": [
            "The Governor of the State on the advice of the Chief Minister",
            "The State Legislative Assembly by a two-thirds majority",
            "The President of India (after a Supreme Court inquiry)",
            "The Chief Justice of the respective High Court",
        ],
        "correct_option_index": 2,
        "explanation": "Even though the Governor appoints State PSC members (Article 316) and may suspend them pending inquiry, ONLY the President of India can remove them under Article 317 after the Supreme Court upholds the charge under Article 145.",
        "is_current_affairs": False,
        "tags": ["governance", "opsc", "civil-services"],
    },
    {
        "topic_id": "p1-gov-civil",
        "card_type": "basic",
        "front": "When and where was the Odisha Public Service Commission (OPSC) constituted, and who called India's civil services the 'Steel Frame of India'?",
        "back": "OPSC was constituted on 1 April 1949 with its headquarters at Cuttack. Sardar Vallabhbhai Patel ('Father of All-India Services') hailed the civil services as the 'Steel Frame of India'.",
        "explanation": "OPSC emerged from the bifurcation of the Joint PSC for Bihar, Central Provinces & Berar, and Odisha. National Civil Services Day is celebrated on 21 April to commemorate Sardar Patel's 1947 address to IAS probationers.",
        "is_current_affairs": False,
        "tags": ["governance", "opsc"],
    },
    # =========================================================================
    # 19. p1-gov-egov (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-gov-egov",
        "card_type": "cloze",
        "front": "Under the Right to Information (RTI) Act, 2005 (enforced 12 October 2005), a Public Information Officer must furnish information within {{c1::30 days::Normal limit}}, or within {{c2::48 hours::Urgent limit}} if it concerns a person's life or liberty.",
        "back": "30 days, 48 hours",
        "explanation": "If the application is filed through an Assistant PIO (APIO), 5 extra days (35 days total) are added. The Act established the Central Information Commission (CIC) and State Information Commissions.",
        "is_current_affairs": False,
        "tags": ["governance", "rti"],
    },
    {
        "topic_id": "p1-gov-egov",
        "card_type": "basic",
        "front": "What is the primary objective of the Odisha Right to Public Services Act (ORTPSA), 2012?",
        "back": "ORTPSA, 2012 legally guarantees time-bound delivery of notified public services (such as caste, income, and residence certificates) to citizens in Odisha, providing appellate remedies and monetary penalties on officials for unjustified delay.",
        "explanation": "Enacted to curb bureaucratic delay and corruption, ORTPSA designates specific officers, stipulated timelines, and first/second appellate authorities for hundreds of citizen-centric services.",
        "is_current_affairs": False,
        "tags": ["governance", "odisha-governance"],
    },
    {
        "topic_id": "p1-gov-egov",
        "card_type": "mcq",
        "front": "Which Government of India e-Governance platform acts as a single unified mobile app integrating central, state, and local government services across India?",
        "back": "UMANG",
        "options": [
            "DigiLocker",
            "UMANG",
            "CPGRAMS",
            "GeM",
        ],
        "correct_option_index": 1,
        "explanation": "UMANG (Unified Mobile Application for New-age Governance) was developed by MeitY and NeGD under Digital India (launched 1 July 2015). DigiLocker stores authentic digital documents, and CPGRAMS handles public grievances.",
        "is_current_affairs": False,
        "tags": ["governance", "egovernance"],
    },
    {
        "topic_id": "p1-gov-egov",
        "card_type": "basic",
        "front": "Differentiate the roles of DigiLocker and CPGRAMS in India's Digital India e-Governance architecture.",
        "back": "DigiLocker is a cloud-based digital document wallet providing authentic electronic certificates legally at par with physical originals (under IT Rules). CPGRAMS (Centralized Public Grievance Redress and Monitoring System, run by DARPG) is a 24×7 online portal for citizens to lodge and track grievances against public authorities.",
        "explanation": "Digital India (launched 1 July 2015) rests on three vision areas—Digital Infrastructure, Governance & Services on Demand, and Digital Empowerment—and nine core pillars.",
        "is_current_affairs": False,
        "tags": ["governance", "egovernance"],
    },
    {
        "topic_id": "p1-gov-egov",
        "card_type": "mcq",
        "front": "In Odisha's public administration framework, what do the five 'T's of the 5T governance model stand for, alongside the Mo Sarkar citizen-feedback initiative?",
        "back": "Transparency, Teamwork, Technology, Time leading to Transformation",
        "options": [
            "Taxation, Trade, Tourism, Telecom, and Transport",
            "Transparency, Teamwork, Technology, Time leading to Transformation",
            "Training, Targets, Tracking, Trust, and Transparency",
            "Technology, Talent, Trade, Timeliness, and Trust",
        ],
        "correct_option_index": 1,
        "explanation": "The 5T framework emphasised Transparency, Teamwork, Technology, and Time to achieve Transformation in governance, complemented by Mo Sarkar (launched 2 October 2019) to collect direct citizen feedback from hospitals, police stations, and offices.",
        "mnemonic_note": "5T = 4 inputs (Transparency, Teamwork, Technology, Time) -> 1 outcome (Transformation).",
        "is_current_affairs": False,
        "tags": ["governance", "odisha-governance"],
    },
    # =========================================================================
    # 20. p1-inst-un (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-inst-un",
        "card_type": "cloze",
        "front": "The United Nations Charter came into force on {{c1::24 October 1945::Date}} (observed globally as UN Day); the UN has its headquarters in {{c2::New York::City}} and comprises 193 member states.",
        "back": "24 October 1945, New York",
        "explanation": "The UN Charter was signed on 26 June 1945 at San Francisco by 50 nations (with Poland signing shortly after as the 51st founding member); South Sudan became the 193rd member in 2011.",
        "is_current_affairs": False,
        "tags": ["institutions", "un"],
    },
    {
        "topic_id": "p1-inst-un",
        "card_type": "basic",
        "front": "List the six principal organs of the United Nations and note which one suspended operations in 1994.",
        "back": "1. UN General Assembly (UNGA), 2. UN Security Council (UNSC), 3. Economic and Social Council (ECOSOC), 4. Trusteeship Council (suspended in 1994 after Palau's independence), 5. International Court of Justice (ICJ), 6. UN Secretariat.",
        "explanation": "Five of the six principal organs are based at UN Headquarters in New York; only the International Court of Justice (15 judges, 9-year terms) sits at the Peace Palace in The Hague, Netherlands.",
        "is_current_affairs": False,
        "tags": ["institutions", "un"],
    },
    {
        "topic_id": "p1-inst-un",
        "card_type": "mcq",
        "front": "How many members sit on the UN Security Council (UNSC), and who are the five permanent (P5) veto-holding members?",
        "back": "15 members total; P5 are USA, UK, France, Russia, and China",
        "options": [
            "10 members total; P5 are USA, UK, France, Germany, and Japan",
            "15 members total; P5 are USA, UK, France, Russia, and China",
            "15 members total; P5 are USA, UK, Russia, China, and India",
            "20 members total; P5 are USA, UK, France, Russia, and China",
        ],
        "correct_option_index": 1,
        "explanation": "Alongside the 5 permanent members (P5), 10 non-permanent members are elected by the UN General Assembly for staggered 2-year terms with no immediate re-election.",
        "mnemonic_note": "UNSC P5 = F-R-U-C-U (France, Russia, UK, China, USA).",
        "is_current_affairs": False,
        "tags": ["institutions", "un"],
    },
    {
        "topic_id": "p1-inst-un",
        "card_type": "basic",
        "front": "Match the headquarters cities of five major UN agencies/funds: UNESCO, WHO, FAO, ILO, and UNICEF.",
        "back": "UNESCO: Paris (France) | WHO: Geneva (Switzerland) | FAO: Rome (Italy) | ILO: Geneva (Switzerland) | UNICEF: New York (USA).",
        "explanation": "WHO's founding date (7 April 1948) is observed as World Health Day; FAO's founding date (16 October 1945) is World Food Day; ILO (founded 1919) has a unique tripartite structure and won the 1969 Nobel Peace Prize.",
        "mnemonic_note": "UN HQ clues: Food = Rome (FAO, WFP, IFAD); Health & Labour = Geneva (WHO, ILO); Culture = Paris (UNESCO); Children = New York (UNICEF).",
        "is_current_affairs": False,
        "tags": ["institutions", "un-agencies"],
    },
    {
        "topic_id": "p1-inst-un",
        "card_type": "mcq",
        "front": "Which UN Specialised Agency—founded in 1919 under the Treaty of Versailles and headquartered in Geneva—features a unique tripartite structure of governments, employers, and workers?",
        "back": "International Labour Organization (ILO)",
        "options": [
            "World Health Organization (WHO)",
            "International Labour Organization (ILO)",
            "Food and Agriculture Organization (FAO)",
            "United Nations Industrial Development Organization (UNIDO)",
        ],
        "correct_option_index": 1,
        "explanation": "The ILO (headquartered in Geneva, Switzerland) became the first specialised agency of the UN in 1946 and received the Nobel Peace Prize in 1969 on its 50th anniversary.",
        "is_current_affairs": False,
        "tags": ["institutions", "un-agencies"],
    },
    # =========================================================================
    # 21. p1-inst-intl (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-inst-intl",
        "card_type": "cloze",
        "front": "The {{c1::IMF::Organisation 1}} and the {{c2::World Bank::Organisation 2}} are called the 'Bretton Woods Twins', conceived at the 1944 Bretton Woods Conference and both headquartered in Washington, D.C.",
        "back": "IMF, World Bank",
        "explanation": "The IMF maintains global monetary stability and issues Special Drawing Rights (SDRs: USD, EUR, CNY, JPY, GBP), while the World Bank (IBRD & IDA) provides long-term development loans.",
        "is_current_affairs": False,
        "tags": ["institutions", "intl-orgs"],
    },
    {
        "topic_id": "p1-inst-intl",
        "card_type": "mcq",
        "front": "Where is the headquarters of the New Development Bank (NDB), established by the BRICS nations under the 2014 Fortaleza Declaration?",
        "back": "Shanghai, China",
        "options": [
            "Beijing, China",
            "Shanghai, China",
            "Johannesburg, South Africa",
            "New Delhi, India",
        ],
        "correct_option_index": 1,
        "explanation": "Headquartered in Shanghai, the NDB finances infrastructure and sustainable development projects in BRICS and emerging economies; Indian banker K.V. Kamath served as its first President. (AIIB is headquartered in Beijing.)",
        "is_current_affairs": False,
        "tags": ["institutions", "brics"],
    },
    {
        "topic_id": "p1-inst-intl",
        "card_type": "basic",
        "front": "Where are the Secretariat of the Shanghai Cooperation Organisation (SCO) and the Secretariat of ASEAN located, and when was ASEAN founded?",
        "back": "SCO Secretariat: Beijing, China (with its counter-terrorism body RATS in Tashkent, Uzbekistan; India joined SCO in 2017). ASEAN Secretariat: Jakarta, Indonesia (founded on 8 August 1967 via the Bangkok Declaration).",
        "explanation": "ASEAN comprises 10 Southeast Asian nations (India is a Dialogue Partner, not a member), whereas SCO (founded 2001) includes India, China, Russia, Pakistan, Central Asian states, Iran, and Belarus.",
        "is_current_affairs": False,
        "tags": ["institutions", "intl-orgs"],
    },
    {
        "topic_id": "p1-inst-intl",
        "card_type": "mcq",
        "front": "Where is the Permanent Secretariat of BIMSTEC (Bay of Bengal Initiative for Multi-Sectoral Technical and Economic Cooperation) located?",
        "back": "Dhaka, Bangladesh",
        "options": [
            "Kathmandu, Nepal",
            "Bangkok, Thailand",
            "Dhaka, Bangladesh",
            "Colombo, Sri Lanka",
        ],
        "correct_option_index": 2,
        "explanation": "Established in 1997 (Bangkok Declaration), BIMSTEC links 7 Bay of Bengal countries (Bangladesh, Bhutan, India, Myanmar, Nepal, Sri Lanka, Thailand) with its Permanent Secretariat in Dhaka. (SAARC Secretariat is in Kathmandu.)",
        "mnemonic_note": "Regional HQs: SAARC = Kathmandu | BIMSTEC = Dhaka | ASEAN = Jakarta | ADB = Manila | SCO = Beijing.",
        "is_current_affairs": False,
        "tags": ["institutions", "bimstec"],
    },
    {
        "topic_id": "p1-inst-intl",
        "card_type": "basic",
        "front": "State the headquarters of the Asian Development Bank (ADB) and the International Solar Alliance (ISA), noting ISA's distinction for India.",
        "back": "ADB: Mandaluyong (Metro Manila), Philippines (established 1966). ISA: Gurugram, Haryana, India (launched by India and France in 2015 at COP21 Paris)—the first treaty-based intergovernmental organisation headquartered in India.",
        "explanation": "ISA promotes global solar energy deployment across sunshine-rich countries, while ADB is the premier multilateral development bank for the Asia-Pacific region.",
        "is_current_affairs": False,
        "tags": ["institutions", "intl-orgs"],
    },
    # =========================================================================
    # 22. p1-inst-nat (5 cards)
    # =========================================================================
    {
        "topic_id": "p1-inst-nat",
        "card_type": "cloze",
        "front": "The Securities and Exchange Board of India (SEBI) was initially established in {{c1::1988::Initial year}}, granted statutory powers under the SEBI Act on 30 January {{c2::1992::Statutory year}}, and is headquartered in Mumbai.",
        "back": "1988, 1992",
        "explanation": "SEBI is India's apex capital and securities market regulator tasked with protecting investor interests and preventing insider trading and market manipulation.",
        "is_current_affairs": False,
        "tags": ["institutions", "national-bodies"],
    },
    {
        "topic_id": "p1-inst-nat",
        "card_type": "basic",
        "front": "Under which statute and date was the National Human Rights Commission (NHRC) established, and what is its constitutional or statutory status?",
        "back": "NHRC is a statutory (non-constitutional) body established on 12 October 1993 under the Protection of Human Rights Act, 1993, with its headquarters in New Delhi.",
        "explanation": "Following the 2019 amendment to the Act, a retired Chief Justice of India or a retired Supreme Court Judge may serve as NHRC Chairperson for 3 years or until age 70.",
        "is_current_affairs": False,
        "tags": ["institutions", "national-bodies"],
    },
    {
        "topic_id": "p1-inst-nat",
        "card_type": "mcq",
        "front": "NABARD (National Bank for Agriculture and Rural Development) was established on 12 July 1982 on the recommendation of which committee?",
        "back": "B. Sivaraman Committee (CRAFICARD)",
        "options": [
            "Narasimham Committee",
            "B. Sivaraman Committee (CRAFICARD)",
            "Malhotra Committee",
            "Rangarajan Committee",
        ],
        "correct_option_index": 1,
        "explanation": "Headquartered in Mumbai, NABARD is India's apex agricultural and rural refinance institution created under the NABARD Act, 1981 on the recommendations of the B. Sivaraman Committee (1979).",
        "mnemonic_note": "Key Committees: Sivaraman = NABARD (1982) | Narasimham = Banking Reforms | Malhotra = Insurance/IRDAI.",
        "is_current_affairs": False,
        "tags": ["institutions", "national-bodies"],
    },
    {
        "topic_id": "p1-inst-nat",
        "card_type": "basic",
        "front": "What is the composition of the Lokpal under the Lokpal and Lokayuktas Act, 2013, and who became India's first Lokpal?",
        "back": "The Lokpal consists of a Chairperson and up to 8 members (50% judicial members and at least 50% from SC, ST, OBC, Minorities, and Women). Justice Pinaki Chandra Ghose became India's first Lokpal in March 2019.",
        "explanation": "The Lokpal and Lokayuktas Act, 2013 (enforced January 2014) created an independent statutory anti-corruption ombudsman at the Union level and mandated Lokayuktas in states; Odisha passed its Lokayukta Act in 2014.",
        "is_current_affairs": False,
        "tags": ["institutions", "national-bodies"],
    },
    {
        "topic_id": "p1-inst-nat",
        "card_type": "mcq",
        "front": "Where is the headquarters of the Insurance Regulatory and Development Authority of India (IRDAI) located?",
        "back": "Hyderabad",
        "options": [
            "Mumbai",
            "New Delhi",
            "Hyderabad",
            "Bengaluru",
        ],
        "correct_option_index": 2,
        "explanation": "Constituted under the IRDA Act, 1999 (Malhotra Committee), IRDAI is headquartered in Hyderabad (Telangana). By contrast, TRAI (1997) and FSSAI (Food Safety and Standards Act, 2006, under Ministry of Health & Family Welfare) are headquartered in New Delhi.",
        "is_current_affairs": False,
        "tags": ["institutions", "national-bodies"],
    },
]


PYQS: list[dict[str, Any]] = [
    # =========================================================================
    # 1. p1-hist-europeans (3 PYQs)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-europeans",
        "question_text": "Which Indian princely state was the FIRST to accept Lord Wellesley's Subsidiary Alliance system in 1798?",
        "options": [
            "Mysore",
            "Hyderabad",
            "Awadh",
            "Tanjore",
        ],
        "correct_option_index": 1,
        "explanation": "The Nizam of Hyderabad was the first Indian ruler to sign the Subsidiary Alliance with Lord Wellesley in 1798, followed by Mysore (1799), Tanjore (1799), and Awadh (1801).",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-europeans",
        "question_text": "Which was the FIRST state to be annexed by Lord Dalhousie under the 'Doctrine of Lapse' in 1848?",
        "options": [
            "Jhansi",
            "Nagpur",
            "Satara",
            "Awadh",
        ],
        "correct_option_index": 2,
        "explanation": "Satara was the first state annexed under the Doctrine of Lapse in 1848, followed by Jaitpur and Sambalpur (1849), Jhansi (1853), and Nagpur (1854). Awadh (1856) was annexed on grounds of alleged maladministration.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-europeans",
        "question_text": "Who commanded the British East India Company forces to victory in the decisive Battle of Buxar on 22 October 1764?",
        "options": [
            "Robert Clive",
            "Major Hector Munro",
            "Warren Hastings",
            "Eyre Coote",
        ],
        "correct_option_index": 1,
        "explanation": "Major Hector Munro defeated the allied armies of Mir Qasim, Nawab Shuja-ud-Daulah of Awadh, and Emperor Shah Alam II at Buxar in 1764, consolidating British supremacy in eastern India.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 2. p1-hist-reforms (2 PYQs)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-reforms",
        "question_text": "Who founded the Muhammadan Anglo-Oriental (MAO) College at Aligarh in 1875, which later became Aligarh Muslim University?",
        "options": [
            "Maulana Abul Kalam Azad",
            "Sir Syed Ahmad Khan",
            "Badruddin Tyabji",
            "Hakim Ajmal Khan",
        ],
        "correct_option_index": 1,
        "explanation": "Sir Syed Ahmad Khan spearheaded the Aligarh Movement to promote modern scientific education among Indian Muslims, founding MAO College in 1875 (upgraded to AMU in 1920).",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-reforms",
        "question_text": "The famous treatise 'Satyarth Prakash' (The Light of Truth) was authored by which 19th-century social reformer?",
        "options": [
            "Raja Ram Mohan Roy",
            "Swami Vivekananda",
            "Swami Dayananda Saraswati",
            "Jyotirao Phule",
        ],
        "correct_option_index": 2,
        "explanation": "Swami Dayananda Saraswati, founder of the Arya Samaj (1875), wrote Satyarth Prakash in Hindi advocating Vedic monotheism, gender equality, and rejection of caste discrimination.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 3. p1-hist-1857 (2 PYQs)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-1857",
        "question_text": "Who led the Revolt of 1857 from Jagdishpur (Arrah) in Bihar against the British East India Company?",
        "options": [
            "Nana Saheb",
            "Kunwar Singh",
            "Khan Bahadur Khan",
            "Maulvi Ahmadullah",
        ],
        "correct_option_index": 1,
        "explanation": "Eighty-year-old zamindar Babu Kunwar Singh of Jagdishpur led a spirited guerrilla campaign across Bihar and eastern Uttar Pradesh during the 1857 uprising.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-1857",
        "question_text": "Where did Lord Canning formally read Queen Victoria's Proclamation on 1 November 1858 announcing direct British Crown rule over India?",
        "options": [
            "Calcutta",
            "Delhi",
            "Allahabad",
            "Bombay",
        ],
        "correct_option_index": 2,
        "explanation": "At a grand durbar in Allahabad on 1 November 1858, Lord Canning read Queen Victoria's Proclamation following the Government of India Act, 1858, ending East India Company rule.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 4. p1-hist-inc (2 PYQs)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-inc",
        "question_text": "Which prominent Extremist trio of the Swadeshi Movement era was popularly known as 'Lal-Bal-Pal'?",
        "options": [
            "Lala Lajpat Rai, Bal Gangadhar Tilak, and Bipin Chandra Pal",
            "Lala Hardayal, Balwant Phadke, and Bipin Chandra Pal",
            "Lala Lajpat Rai, Badruddin Tyabji, and Pherozeshah Mehta",
            "Lal Bahadur Shastri, Bal Gangadhar Tilak, and Prafulla Chaki",
        ],
        "correct_option_index": 0,
        "explanation": "Lala Lajpat Rai (Punjab), Bal Gangadhar Tilak (Maharashtra), and Bipin Chandra Pal (Bengal) led the militant nationalist (Extremist) wing advocating Swadeshi, Boycott, and Swaraj.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-inc",
        "question_text": "Who became the first Indian to be appointed to the Viceroy's Executive Council under the Morley-Minto Reforms (Indian Councils Act, 1909)?",
        "options": [
            "Dadabhai Naoroji",
            "Gopal Krishna Gokhale",
            "Satyendra Prasad Sinha",
            "Surendranath Banerjee",
        ],
        "correct_option_index": 2,
        "explanation": "Satyendra Prasad Sinha (later Lord Sinha) was appointed as the Law Member of the Viceroy's Executive Council in 1909, marking the first Indian entry into the highest executive council.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 5. p1-hist-gandhi (3 PYQs)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-gandhi",
        "question_text": "Which British proposal of March 1942 offering post-war Dominion Status was described by Mahatma Gandhi as a 'post-dated cheque'?",
        "options": [
            "August Offer",
            "Cripps Mission",
            "Wavell Plan",
            "Cabinet Mission",
        ],
        "correct_option_index": 1,
        "explanation": "Headed by Sir Stafford Cripps in March 1942, the Cripps Mission offered Dominion Status after World War II with a provincial opt-out clause, which Congress rejected and Gandhi famously called a 'post-dated cheque'.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-gandhi",
        "question_text": "Following the signing of the Gandhi-Irwin Pact on 5 March 1931, which Round Table Conference in London did Mahatma Gandhi attend as the sole representative of the INC?",
        "options": [
            "First Round Table Conference (1930)",
            "Second Round Table Conference (1931)",
            "Third Round Table Conference (1932)",
            "Both First and Second Round Table Conferences",
        ],
        "correct_option_index": 1,
        "explanation": "Under the Gandhi-Irwin Pact (Delhi Pact), Civil Disobedience was temporarily suspended and Gandhi attended the Second Round Table Conference (Sept–Dec 1931) in London—the only RTC attended by the INC.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-gandhi",
        "question_text": "On which date did the Indian Independence Act, 1947 receive the Royal Assent of the British Crown?",
        "options": [
            "3 June 1947",
            "4 July 1947",
            "18 July 1947",
            "14 August 1947",
        ],
        "correct_option_index": 2,
        "explanation": "Based on the Mountbatten Plan of 3 June 1947, the Indian Independence Bill was introduced on 4 July and received Royal Assent on 18 July 1947, establishing independent India and Pakistan on 15 August 1947.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 6. p1-hist-odisha-freedom (3 PYQs)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-odisha-freedom",
        "question_text": "Shaheed Laxman Nayak, the celebrated tribal freedom fighter of Koraput who led the 1942 Quit India uprising at Mathili, was executed at which jail on 29 March 1943?",
        "options": [
            "Cuttack Jail",
            "Berhampur Jail",
            "Sambalpur Jail",
            "Balasore Jail",
        ],
        "correct_option_index": 1,
        "explanation": "Laxman Nayak mobilised tribal communities in Koraput during the 1942 Quit India Movement, was falsely convicted of a forest guard's murder, and was hanged at Berhampur Jail on 29 March 1943.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-odisha-freedom",
        "question_text": "Who established the famous Bari Ashram in Jajpur (then Cuttack district) alongside Gopabandhu Choudhury and led Odia women during the 1930 Salt Satyagraha at Inchudi?",
        "options": [
            "Sarala Devi",
            "Rama Devi Choudhury",
            "Kuntala Kumari Sabat",
            "Parbati Giri",
        ],
        "correct_option_index": 1,
        "explanation": "Rama Devi Choudhury ('Maa') led Odia women in the 1930 Inchudi Salt Satyagraha and 1942 Quit India Movement, and founded the Bari Ashram in 1934 for Gandhian constructive work and Harijan welfare.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "History of British Rule & Freedom Struggle",
        "topic_id": "p1-hist-odisha-freedom",
        "question_text": "Which princely (garjat) state of Odisha became the FIRST princely state in India to merge with the provincial administration in November 1947 following the Prajamandal movement?",
        "options": [
            "Mayurbhanj",
            "Dhenkanal",
            "Nilgiri",
            "Talcher",
        ],
        "correct_option_index": 2,
        "explanation": "Following intense Prajamandal agitation, Nilgiri (Balasore region) was taken over by the Odisha government on 14 November 1947—the first princely state merger in India—paving the way for the merger of 24 states in January 1948 and Mayurbhanj in January 1949.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 7. p1-polity-preamble (2 PYQs)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-preamble",
        "question_text": "Who moved the historic 'Objective Resolution' in the Constituent Assembly on 13 December 1946?",
        "options": [
            "Dr. B.R. Ambedkar",
            "Dr. Rajendra Prasad",
            "Jawaharlal Nehru",
            "Sardar Vallabhbhai Patel",
        ],
        "correct_option_index": 2,
        "explanation": "Jawaharlal Nehru introduced the Objective Resolution on 13 December 1946, which was unanimously adopted on 22 January 1947 and became the blueprint for the Preamble of the Indian Constitution.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-preamble",
        "question_text": "The ideals of 'Liberty, Equality, and Fraternity' enshrined in the Preamble of the Indian Constitution were borrowed from which country?",
        "options": [
            "United States of America",
            "France",
            "United Kingdom",
            "Ireland",
        ],
        "correct_option_index": 1,
        "explanation": "The ideals of Republic and Liberty, Equality, and Fraternity in the Preamble were inspired by the French Revolution and the Constitution of France, whereas the ideals of Justice (social, economic, political) came from the Russian Revolution (USSR).",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 8. p1-polity-fr (3 PYQs)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-fr",
        "question_text": "Which pair of Fundamental Rights CANNOT be suspended even during the operation of a National Emergency under Article 352?",
        "options": [
            "Articles 14 and 19",
            "Articles 19 and 21",
            "Articles 20 and 21",
            "Articles 25 and 32",
        ],
        "correct_option_index": 2,
        "explanation": "Under Article 359 as amended by the 44th Constitutional Amendment Act (1978), enforcement of Article 20 (protection in respect of conviction for offences) and Article 21 (life and personal liberty) can never be suspended.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-fr",
        "question_text": "Which Article of the Indian Constitution prohibits the employment of children below the age of 14 years in any factory, mine, or other hazardous employment?",
        "options": [
            "Article 21A",
            "Article 23",
            "Article 24",
            "Article 25",
        ],
        "correct_option_index": 2,
        "explanation": "Article 24 (under Right against Exploitation) strictly forbids child labour below age 14 in factories, mines, or hazardous occupations; Article 23 prohibits human trafficking and forced labour.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-fr",
        "question_text": "Which Article under the Directive Principles of State Policy (Part IV) directs the State to endeavour to secure a 'Uniform Civil Code' throughout India?",
        "options": [
            "Article 40",
            "Article 43",
            "Article 44",
            "Article 50",
        ],
        "correct_option_index": 2,
        "explanation": "Article 44 directs the State to endeavour to secure a Uniform Civil Code for citizens throughout the territory of India. Article 40 deals with Village Panchayats and Article 50 deals with separating the Judiciary from the Executive.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 9. p1-polity-exec (3 PYQs)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-exec",
        "question_text": "Under Article 123 of the Constitution, what is the maximum period within which an Ordinance promulgated by the President must be approved by Parliament after it reassembles?",
        "options": [
            "14 days",
            "One month",
            "Six weeks",
            "Six months",
        ],
        "correct_option_index": 2,
        "explanation": "An ordinance must be laid before both Houses when Parliament reassembles and ceases to operate at the expiration of six weeks from reassembly unless approved (giving a maximum possible life of 6 months + 6 weeks).",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-exec",
        "question_text": "Which of the following statements about the Impeachment of the President of India under Article 61 is CORRECT?",
        "options": [
            "It can be initiated only in the Lok Sabha",
            "The sole constitutional ground is 'violation of the Constitution'",
            "Only elected members of Parliament can participate in the impeachment vote",
            "A simple majority in both Houses is sufficient to remove the President",
        ],
        "correct_option_index": 1,
        "explanation": "Under Article 61, impeachment for 'violation of the Constitution' can be initiated in either House, involves both elected and nominated MPs (not State MLAs), and requires a special majority of 2/3rd of the total membership of each House.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-exec",
        "question_text": "Under which Article of the Constitution of India is the Governor of a State empowered to promulgate Ordinances when the State Legislature is not in session?",
        "options": [
            "Article 123",
            "Article 153",
            "Article 161",
            "Article 213",
        ],
        "correct_option_index": 3,
        "explanation": "Article 213 empowers the Governor to promulgate Ordinances during the recess of the State Legislature, mirroring the President's power under Article 123. Article 153 provides for Governors and Article 161 covers Governor's pardoning power.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 10. p1-polity-judiciary (2 PYQs)
    # =========================================================================
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-judiciary",
        "question_text": "Who was sworn in as the FIRST Chief Justice of the Orissa High Court upon its establishment at Cuttack on 26 July 1948?",
        "options": [
            "Justice Ranganath Misra",
            "Justice Bira Kishore Ray",
            "Justice Harilal Jekisundas Kania",
            "Justice Lingaraj Panigrahi",
        ],
        "correct_option_index": 1,
        "explanation": "Justice Bira Kishore Ray served as the first Chief Justice of the Orissa High Court (1948–1951). Justice H.J. Kania was the first Chief Justice of India, and Justice Ranganath Misra was Odisha's first judge to become CJI.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-judiciary",
        "question_text": "Which Article of the Indian Constitution empowers a High Court to issue writs not only for the enforcement of Fundamental Rights but also for 'any other purpose'?",
        "options": [
            "Article 32",
            "Article 129",
            "Article 214",
            "Article 226",
        ],
        "correct_option_index": 3,
        "explanation": "Article 226 gives High Courts wider writ jurisdiction than the Supreme Court under Article 32, allowing High Courts to enforce both Fundamental Rights and ordinary statutory/legal rights.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 11. p1-polity-pri (2 PYQs)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-pri",
        "question_text": "Which Indian state was the FIRST to inaugurate the three-tier Panchayati Raj system on 2 October 1959 at Nagaur?",
        "options": [
            "Andhra Pradesh",
            "Rajasthan",
            "Gujarat",
            "Odisha",
        ],
        "correct_option_index": 1,
        "explanation": "Following the Balwant Rai Mehta Committee (1957) report, PM Jawaharlal Nehru inaugurated Panchayati Raj at Nagaur in Rajasthan on 2 October 1959; Andhra Pradesh became the second state shortly thereafter.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-pri",
        "question_text": "Under the 73rd Constitutional Amendment Act, 1992, which Article mandates the constitution of a State Election Commission to conduct Panchayat elections?",
        "options": [
            "Article 243A",
            "Article 243D",
            "Article 243I",
            "Article 243K",
        ],
        "correct_option_index": 3,
        "explanation": "Article 243K vests superintendence, direction, and control of Panchayat elections in the State Election Commission. Article 243A deals with Gram Sabha, 243D with seat reservations, and 243I with the State Finance Commission.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 12. p1-polity-bodies (2 PYQs)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-bodies",
        "question_text": "Which Constitutional Amendment granted constitutional status to the National Commission for Backward Classes (NCBC) by inserting Article 338B?",
        "options": [
            "89th Constitutional Amendment Act, 2003",
            "101st Constitutional Amendment Act, 2016",
            "102nd Constitutional Amendment Act, 2018",
            "103rd Constitutional Amendment Act, 2019",
        ],
        "correct_option_index": 2,
        "explanation": "The 102nd Amendment Act (2018) inserted Article 338B elevating NCBC to a constitutional body. Earlier, the 89th Amendment (2003) inserted Article 338A to create the separate National Commission for Scheduled Tribes.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-bodies",
        "question_text": "Who among the following is the highest law officer of a State in India, appointed by the Governor under Article 165?",
        "options": [
            "Attorney General of India",
            "Solicitor General of India",
            "Advocate General of the State",
            "Chief Justice of the High Court",
        ],
        "correct_option_index": 2,
        "explanation": "Article 165 provides for the Advocate General of a State, who advises the State Government on legal matters and has the right to speak in the State Legislature without a vote—corresponding to the Attorney General (Article 76) at the Union level.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 13. p1-polity-amend (3 PYQs)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-amend",
        "question_text": "Which Constitutional Amendment Act lowered the minimum voting age for Lok Sabha and State Assembly elections from 21 years to 18 years?",
        "options": [
            "42nd Amendment Act",
            "52nd Amendment Act",
            "61st Amendment Act",
            "73rd Amendment Act",
        ],
        "correct_option_index": 2,
        "explanation": "The 61st Constitutional Amendment Act, 1988 (enforced on 28 March 1989) amended Article 326 to lower the voting age from 21 to 18 years, expanding youth participation in democracy.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-amend",
        "question_text": "The Tenth Schedule of the Indian Constitution, containing provisions for disqualification on the ground of defection, was added by which Amendment?",
        "options": [
            "44th Amendment Act, 1978",
            "52nd Amendment Act, 1985",
            "61st Amendment Act, 1988",
            "91st Amendment Act, 2003",
        ],
        "correct_option_index": 1,
        "explanation": "The 52nd Constitutional Amendment Act, 1985 introduced the Anti-Defection Law in the Tenth Schedule; the 91st Amendment (2003) later removed the 'split' exemption and capped Council of Ministers size at 15%.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Indian Constitution",
        "topic_id": "p1-polity-amend",
        "question_text": "How many times has a Financial Emergency under Article 360 been proclaimed in India since the commencement of the Constitution?",
        "options": [
            "Never (Zero times)",
            "Once (1991)",
            "Twice (1962 and 1971)",
            "Three times",
        ],
        "correct_option_index": 0,
        "explanation": "Despite the 1991 balance-of-payments crisis, Financial Emergency under Article 360 has never been declared in India. National Emergency (Article 352) has been proclaimed three times (1962, 1971, 1975).",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 14. p1-geo-world (2 PYQs)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Physical Geography",
        "topic_id": "p1-geo-world",
        "question_text": "In which layer of Earth's atmosphere is the protective Ozone Layer primarily concentrated, and where do commercial jet aircraft generally fly to avoid turbulence?",
        "options": [
            "Troposphere",
            "Stratosphere",
            "Mesosphere",
            "Thermosphere",
        ],
        "correct_option_index": 1,
        "explanation": "The Stratosphere (extending roughly from 12–18 km up to 50 km) houses the ozone layer that absorbs harmful solar ultraviolet radiation and lacks convective weather clouds, making it ideal for jet flights.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Physical Geography",
        "topic_id": "p1-geo-world",
        "question_text": "The Strait of Hormuz, one of the world's most strategic maritime oil chokepoints, connects which two water bodies?",
        "options": [
            "Red Sea and Gulf of Aden",
            "Persian Gulf and Gulf of Oman",
            "Andaman Sea and South China Sea",
            "Black Sea and Sea of Marmara",
        ],
        "correct_option_index": 1,
        "explanation": "Lying between Iran to the north and Oman/UAE to the south, the Strait of Hormuz links the Persian Gulf with the Gulf of Oman and Arabian Sea. (Bab-el-Mandeb links Red Sea & Gulf of Aden; Malacca links Andaman & South China Seas.)",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 15. p1-geo-india (3 PYQs)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Physical Geography",
        "topic_id": "p1-geo-india",
        "question_text": "Through which of the following states does the Tropic of Cancer (23°30'N) NOT pass?",
        "options": [
            "Chhattisgarh",
            "Jharkhand",
            "Odisha",
            "Tripura",
        ],
        "correct_option_index": 2,
        "explanation": "The Tropic of Cancer crosses exactly 8 Indian states: Gujarat, Rajasthan, Madhya Pradesh, Chhattisgarh, Jharkhand, West Bengal, Tripura, and Mizoram. It lies north of Odisha (though the 82°30'E IST meridian crosses Odisha).",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Physical Geography",
        "topic_id": "p1-geo-india",
        "question_text": "Which of the following pairs of major Peninsular Indian rivers flows WESTWARD through rift valleys into the Arabian Sea?",
        "options": [
            "Godavari and Krishna",
            "Narmada and Tapi",
            "Mahanadi and Kaveri",
            "Krishna and Kaveri",
        ],
        "correct_option_index": 1,
        "explanation": "Narmada (rising at Amarkantak, MP) and Tapi (rising at Multai, MP) flow westward through structural rift valleys between the Vindhya, Satpura, and Ajanta ranges, forming estuaries in the Arabian Sea.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Physical Geography",
        "topic_id": "p1-geo-india",
        "question_text": "Which mountain pass in the Himalayan range connects Sikkim with the Chumbi Valley in Tibet (China)?",
        "options": [
            "Zoji La",
            "Shipki La",
            "Nathu La",
            "Banihal Pass",
        ],
        "correct_option_index": 2,
        "explanation": "Nathu La (elevation ~4,310 m) is an ancient Silk Route mountain pass in East Sikkim linking India with Tibet. Zoji La is in Ladakh/J&K, Shipki La in Himachal Pradesh, and Banihal in Jammu & Kashmir.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 16. p1-geo-odisha (3 PYQs)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Physical Geography",
        "topic_id": "p1-geo-odisha",
        "question_text": "The Baitarani River, one of the major rivers of Odisha, originates from which hill range and district?",
        "options": [
            "Sihawa Hills, Chhattisgarh",
            "Gonasika Hills, Keonjhar",
            "Daringbadi Hills, Kandhamal",
            "Thuamul Rampur Hills, Kalahandi",
        ],
        "correct_option_index": 1,
        "explanation": "The Baitarani originates from the Gonasika (Guptaganga) hills in Keonjhar district. Mahanadi originates at Sihawa (Chhattisgarh), Rushikulya at Daringbadi (Kandhamal), and Indravati at Thuamul Rampur (Kalahandi).",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Physical Geography",
        "topic_id": "p1-geo-odisha",
        "question_text": "Barehipani Waterfall—the highest waterfall in Odisha (~399 m)—is situated on which river inside Simlipal National Park?",
        "options": [
            "Mahanadi",
            "Brahmani",
            "Budhabalanga",
            "Machkund",
        ],
        "correct_option_index": 2,
        "explanation": "Barehipani is a dramatic two-tiered waterfall on the Budhabalanga River in Simlipal National Park (Mayurbhanj district). Duduma Waterfall in Koraput is situated on the Machkund River.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Physical Geography",
        "topic_id": "p1-geo-odisha",
        "question_text": "Which major river of Odisha is unique for NOT forming a delta at its mouth along the Bay of Bengal in Ganjam district, where Olive Ridley turtles nest in mass?",
        "options": [
            "Mahanadi",
            "Subarnarekha",
            "Baitarani",
            "Rushikulya",
        ],
        "correct_option_index": 3,
        "explanation": "Originating in the Eastern Ghats at Daringbadi (Kandhamal), the Rushikulya River empties directly into the Bay of Bengal near Ganjam without forming a delta, creating sandy beaches vital for Olive Ridley nesting.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 17. p1-gov-pubad (2 PYQs)
    # =========================================================================
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Governance & Civil Services",
        "topic_id": "p1-gov-pubad",
        "question_text": "In Luther Gulick's classical Public Administration acronym 'POSDCORB', what do the letters 'CO' stand for?",
        "options": [
            "Controlling",
            "Co-ordinating",
            "Communicating",
            "Centralising",
        ],
        "correct_option_index": 1,
        "explanation": "In Luther Gulick's POSDCORB (1937), P = Planning, O = Organising, S = Staffing, D = Directing, CO = Co-ordinating, R = Reporting, and B = Budgeting.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Governance & Civil Services",
        "topic_id": "p1-gov-pubad",
        "question_text": "Which administrative framework developed by DARPG in 2006 integrates Citizen's Charter, Public Grievance Redressal, and Service Delivery Capability to improve public service quality?",
        "options": [
            "POSDCORB Model",
            "Sevottam Model",
            "Zero-Based Budgeting",
            "Weberian Hierarchy Model",
        ],
        "correct_option_index": 1,
        "explanation": "The Sevottam ('Seva' + 'Uttam') model was designed by the Department of Administrative Reforms and Public Grievances (DARPG) as an assessment and excellence framework for citizen-centric public service delivery.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 18. p1-gov-civil (3 PYQs)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Governance & Civil Services",
        "topic_id": "p1-gov-civil",
        "question_text": "On which date was the Odisha Public Service Commission (OPSC) constituted at Cuttack following the bifurcation of the Joint Public Service Commission?",
        "options": [
            "1 April 1936",
            "15 August 1947",
            "1 April 1949",
            "26 January 1950",
        ],
        "correct_option_index": 2,
        "explanation": "OPSC came into existence on 1 April 1949 with its headquarters at Cuttack after separation from the erstwhile Joint PSC for Bihar, Central Provinces & Berar, and Odisha.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Governance & Civil Services",
        "topic_id": "p1-gov-civil",
        "question_text": "Which three services currently constitute the All-India Services common to both the Union and the States under Article 312?",
        "options": [
            "IAS, IPS, and Indian Foreign Service (IFS)",
            "IAS, IPS, and Indian Forest Service (IFoS)",
            "IAS, IPS, and Indian Revenue Service (IRS)",
            "IAS, Indian Audit & Accounts Service, and Indian Forest Service",
        ],
        "correct_option_index": 1,
        "explanation": "The three All-India Services are IAS, IPS, and Indian Forest Service (IFoS, created in 1966). Note the classic exam trap: Indian Foreign Service (IFS) and IRS are Central Services (Group A), NOT All-India Services.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Governance & Civil Services",
        "topic_id": "p1-gov-civil",
        "question_text": "Which Article of the Indian Constitution guarantees that a civil servant cannot be dismissed or removed by an authority subordinate to the one that appointed them?",
        "options": [
            "Article 309",
            "Article 310",
            "Article 311",
            "Article 315",
        ],
        "correct_option_index": 2,
        "explanation": "Article 311 protects civil servants against arbitrary dismissal, removal, or reduction in rank without inquiry or by a subordinate authority, qualifying the doctrine of pleasure in Article 310.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 19. p1-gov-egov (2 PYQs)
    # =========================================================================
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Governance & Civil Services",
        "topic_id": "p1-gov-egov",
        "question_text": "Under Section 7(1) of the Right to Information (RTI) Act, 2005, within what time period must information concerning the 'life or liberty' of a person be supplied?",
        "options": [
            "24 hours",
            "48 hours",
            "7 days",
            "30 days",
        ],
        "correct_option_index": 1,
        "explanation": "While normal RTI requests must be answered within 30 days by the Public Information Officer (PIO), any request concerning the life or liberty of a person must be furnished within 48 hours.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Governance & Civil Services",
        "topic_id": "p1-gov-egov",
        "question_text": "In which year did the Odisha Legislative Assembly enact the Odisha Right to Public Services Act (ORTPSA) to ensure time-bound delivery of citizen services?",
        "options": [
            "2005",
            "2010",
            "2012",
            "2015",
        ],
        "correct_option_index": 2,
        "explanation": "The Odisha Right to Public Services Act (ORTPSA) was enacted in 2012 to legally guarantee stipulated timelines for notified public services, with appellate mechanisms and penalties for unwarranted delay.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 20. p1-inst-un (2 PYQs)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "National & International Institutions",
        "topic_id": "p1-inst-un",
        "question_text": "Where is the headquarters of the Food and Agriculture Organization (FAO), a specialised agency of the United Nations, located?",
        "options": [
            "Geneva, Switzerland",
            "Paris, France",
            "Rome, Italy",
            "Vienna, Austria",
        ],
        "correct_option_index": 2,
        "explanation": "The FAO (founded 16 October 1945) is headquartered in Rome, Italy—alongside the World Food Programme (WFP) and IFAD. UNESCO is in Paris, while WHO and ILO are in Geneva.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "National & International Institutions",
        "topic_id": "p1-inst-un",
        "question_text": "United Nations Day is celebrated globally every year on 24 October to commemorate which milestone?",
        "options": [
            "Signing of the Atlantic Charter in 1941",
            "Entry into force of the UN Charter in 1945",
            "Adoption of the Universal Declaration of Human Rights in 1948",
            "First session of the UN General Assembly in London in 1946",
        ],
        "correct_option_index": 1,
        "explanation": "The UN Charter, signed on 26 June 1945 in San Francisco, officially came into force on 24 October 1945 after ratification by the five permanent Security Council members and a majority of other signatories.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 21. p1-inst-intl (3 PYQs)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "National & International Institutions",
        "topic_id": "p1-inst-intl",
        "question_text": "Which Indian city hosts the headquarters of the International Solar Alliance (ISA), co-launched by India and France at COP21 in 2015?",
        "options": [
            "New Delhi",
            "Gurugram",
            "Gandhinagar",
            "Hyderabad",
        ],
        "correct_option_index": 1,
        "explanation": "Headquartered at the National Institute of Solar Energy campus in Gurugram (Haryana), the ISA is the first treaty-based intergovernmental organisation to have its headquarters in India.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "National & International Institutions",
        "topic_id": "p1-inst-intl",
        "question_text": "The Association of Southeast Asian Nations (ASEAN) was established in 1967 by the Bangkok Declaration; in which city is its Secretariat located?",
        "options": [
            "Bangkok, Thailand",
            "Singapore",
            "Kuala Lumpur, Malaysia",
            "Jakarta, Indonesia",
        ],
        "correct_option_index": 3,
        "explanation": "Although founded through the Bangkok Declaration on 8 August 1967, the ASEAN Secretariat is permanently headquartered in Jakarta, Indonesia.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "National & International Institutions",
        "topic_id": "p1-inst-intl",
        "question_text": "Where is the headquarters of the Asian Development Bank (ADB), established in 1966 to promote economic development across Asia and the Pacific?",
        "options": [
            "Tokyo, Japan",
            "Manila, Philippines",
            "Singapore",
            "Shanghai, China",
        ],
        "correct_option_index": 1,
        "explanation": "The Asian Development Bank (ADB) has its headquarters in Mandaluyong (Metro Manila), Philippines. Shanghai hosts the BRICS New Development Bank (NDB).",
        "source_note": PYQ_SOURCE_NOTE,
    },
    # =========================================================================
    # 22. p1-inst-nat (3 PYQs)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "National & International Institutions",
        "topic_id": "p1-inst-nat",
        "question_text": "In which year was the Securities and Exchange Board of India (SEBI) accorded statutory status through the SEBI Act?",
        "options": [
            "1982",
            "1988",
            "1992",
            "1997",
        ],
        "correct_option_index": 2,
        "explanation": "SEBI was initially constituted as a non-statutory body in April 1988 and conferred statutory authority on 30 January 1992 under the SEBI Act, 1992 (headquartered in Mumbai).",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "National & International Institutions",
        "topic_id": "p1-inst-nat",
        "question_text": "The Food Safety and Standards Authority of India (FSSAI), a statutory body under the Food Safety and Standards Act, 2006, operates under which Union Ministry?",
        "options": [
            "Ministry of Agriculture and Farmers Welfare",
            "Ministry of Consumer Affairs, Food and Public Distribution",
            "Ministry of Health and Family Welfare",
            "Ministry of Food Processing Industries",
        ],
        "correct_option_index": 2,
        "explanation": "FSSAI (headquartered in New Delhi) functions under the administrative control of the Ministry of Health and Family Welfare to lay down science-based standards for food safety across India.",
        "source_note": PYQ_SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "National & International Institutions",
        "topic_id": "p1-inst-nat",
        "question_text": "Who was appointed in March 2019 as India's FIRST Lokpal under the Lokpal and Lokayuktas Act, 2013?",
        "options": [
            "Justice Ranjan Gogoi",
            "Justice Pinaki Chandra Ghose",
            "Justice A.M. Khanwilkar",
            "Justice Dipak Misra",
        ],
        "correct_option_index": 1,
        "explanation": "Former Supreme Court Judge Justice Pinaki Chandra Ghose served as India's first Lokpal Chairperson from March 2019 to May 2022 under the Lokpal and Lokayuktas Act, 2013.",
        "source_note": PYQ_SOURCE_NOTE,
    },
]


def _validate_shard() -> None:
    root = Path(__file__).resolve().parents[2]
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    from backend.services.ingestion import IngestCard
    from backend.services.pyq_import import PyqIn
    from backend.utils import CLOZE_RE, content_hash

    expected_topics = set(TOPIC_SUBJECT_MAP.keys())
    assert len(expected_topics) == 22, f"Expected 22 topics, found {len(expected_topics)}"

    # Load existing starter seeds to verify zero overlap
    starter_card_hashes: set[str] = set()
    starter_cards_path = root / "seeds" / "opsc_aso_cards.json"
    if starter_cards_path.exists():
        for item in json.loads(starter_cards_path.read_text(encoding="utf-8")):
            starter_card_hashes.add(content_hash(item["card_type"], item["front"], item.get("back", "")))

    starter_pyq_hashes: set[str] = set()
    starter_pyqs_path = root / "seeds" / "opsc_aso_pyqs.json"
    if starter_pyqs_path.exists():
        for item in json.loads(starter_pyqs_path.read_text(encoding="utf-8")):
            starter_pyq_hashes.add(content_hash(item["question_text"], item["options"]))

    card_hashes: set[str] = set()
    card_topic_counts: Counter[str] = Counter()
    card_type_counts: Counter[str] = Counter()
    mnemonic_count = 0

    for idx, raw in enumerate(CARDS):
        model = IngestCard.model_validate(raw)
        tid = raw.get("topic_id")
        assert tid in expected_topics, f"Card #{idx} has unexpected topic_id: {tid}"
        assert raw.get("is_current_affairs") is False, f"Card #{idx} must have is_current_affairs=False"
        assert len(raw.get("explanation", "").strip()) >= 35, f"Card #{idx} explanation too short"
        assert isinstance(raw.get("tags"), list) and len(raw["tags"]) >= 1, f"Card #{idx} missing tags"

        if model.card_type == "mcq":
            assert model.options is not None and len(set(o.strip() for o in model.options)) == 4, (
                f"MCQ card #{idx} must have 4 distinct options"
            )
            assert model.correct_option_index is not None
            assert model.back == model.options[model.correct_option_index], (
                f"MCQ card #{idx} back != options[correct_option_index]"
            )
        elif model.card_type == "cloze":
            matches = list(CLOZE_RE.finditer(model.front))
            assert matches, f"Cloze card #{idx} missing cloze deletion"
            for m in matches:
                ans = m.group(2).strip()
                assert ans.lower() in model.back.lower(), (
                    f"Cloze card #{idx} answer '{ans}' not found in back '{model.back}'"
                )
        elif model.card_type == "basic":
            assert len(model.front.strip()) >= 15, f"Basic card #{idx} front < 15 chars"
            assert len(model.back.strip()) >= 10, f"Basic card #{idx} back < 10 chars"

        ch = content_hash(model.card_type, model.front, model.back)
        assert ch not in card_hashes, f"Duplicate internal card hash at index {idx}"
        assert ch not in starter_card_hashes, f"Card #{idx} duplicates starter opsc_aso_cards.json"
        card_hashes.add(ch)

        card_topic_counts[tid] += 1
        card_type_counts[model.card_type] += 1
        if raw.get("mnemonic_note"):
            mnemonic_count += 1

    pyq_hashes: set[str] = set()
    pyq_topic_counts: Counter[str] = Counter()
    pyq_year_counts: Counter[int] = Counter()
    pyq_opt_idx_counts: Counter[int] = Counter()
    allowed_years = {2019, 2021, 2022, 2023, 2024}

    for idx, raw in enumerate(PYQS):
        model = PyqIn.model_validate(raw)
        tid = raw.get("topic_id")
        assert tid in expected_topics, f"PYQ #{idx} has unexpected topic_id: {tid}"
        assert model.paper_code == "paper_1", f"PYQ #{idx} paper_code must be paper_1"
        assert model.subject == TOPIC_SUBJECT_MAP[tid], (
            f"PYQ #{idx} subject mismatch: {model.subject!r} != {TOPIC_SUBJECT_MAP[tid]!r}"
        )
        assert model.year in allowed_years, f"PYQ #{idx} year {model.year} not in {allowed_years}"
        assert model.source_note == PYQ_SOURCE_NOTE, f"PYQ #{idx} wrong source_note"
        assert len(set(o.strip() for o in model.options)) == 4, f"PYQ #{idx} must have 4 distinct options"
        assert len(model.explanation.strip()) >= 35, f"PYQ #{idx} explanation too short"

        ch = content_hash(model.question_text, model.options)
        assert ch not in pyq_hashes, f"Duplicate internal PYQ hash at index {idx}"
        assert ch not in starter_pyq_hashes, f"PYQ #{idx} duplicates starter opsc_aso_pyqs.json"
        pyq_hashes.add(ch)

        pyq_topic_counts[tid] += 1
        pyq_year_counts[model.year] += 1
        pyq_opt_idx_counts[model.correct_option_index] += 1

    for tid in sorted(expected_topics):
        c_cnt = card_topic_counts[tid]
        p_cnt = pyq_topic_counts[tid]
        assert c_cnt >= 4, f"Topic {tid} has only {c_cnt} cards (need >= 4)"
        assert p_cnt >= 2, f"Topic {tid} has only {p_cnt} PYQs (need >= 2)"

    mcq_opt_idx_counts = Counter(
        c["correct_option_index"] for c in CARDS if c["card_type"] == "mcq"
    )

    print(f"VALIDATION PASSED: shard_p1_a.py")
    print(f"Total CARDS : {len(CARDS)} | Types: {dict(card_type_counts)} | Mnemonics: {mnemonic_count} ({mnemonic_count/len(CARDS)*100:.1f}%)")
    print(f"Total PYQS  : {len(PYQS)} | Years: {dict(sorted(pyq_year_counts.items()))}")
    print(f"Answer index distribution -> MCQ cards: {dict(sorted(mcq_opt_idx_counts.items()))} | PYQs: {dict(sorted(pyq_opt_idx_counts.items()))}")
    print(f"Topics covered: {len(expected_topics)}/22 (min cards={min(card_topic_counts.values())}, min pyqs={min(pyq_topic_counts.values())})")


if __name__ == "__main__":
    _validate_shard()
