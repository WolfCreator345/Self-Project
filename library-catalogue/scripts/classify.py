import re, json, sys, collections, openpyxl

SRC = sys.argv[1]

SUBJECTS = {  # rack letter: (name, cover colour from, to)
 'A': ('Law & Jurisprudence', '#5C1420', '#8D2130'),
 'B': ('Cyber Security & Digital Forensics', '#0D2B45', '#155079'),
 'C': ('Computer Science, AI & Data', '#3B1450', '#672985'),
 'D': ('Forensic Science & Criminalistics', '#10403A', '#1C675C'),
 'E': ('Forensic Medicine, Toxicology & Pharmacology', '#4A1A2E', '#7E2D4F'),
 'F': ('Chemistry, Life Sciences & Forensic DNA', '#123C63', '#2264A0'),
 'G': ('Criminology, Victimology & Forensic Psychology', '#2B2163', '#4A3A9E'),
 'H': ('Public Administration, Government Rules & Security', '#4A3508', '#765A1B'),
 'J': ('General Reference, Self-help & Competitive Exams', '#25303D', '#44556B'),
 'K': ('Fiction & Literature', '#7A2E12', '#A94620'),
}

def norm_class(raw):
    """Return (normalised DDC string or '', note)."""
    if raw is None or str(raw).strip() == '':
        return '', ''
    s = str(raw).strip()
    special = {'65.8.4': ('658.4', 'Class No. "65.8.4" read as 658.4'),
               '083.003.54': ('003.54', 'Class No. "083.003.54" read as 003.54')}
    if s in special: return special[s]
    note = ''
    if '/' in s:
        s = s.split('/')[0]; note = 'Book No. was typed into the Class No. cell'
    s = s.replace(' ', '')
    if isinstance(raw, float) or re.fullmatch(r'\d+(\.\d+)?', s):
        ip, _, fp = s.partition('.')
        if len(ip) < 3:
            if note == '': note = f'Leading zeros restored ({s})'
            ip = ip.zfill(3)
        s = ip + ('.' + fp if fp and fp.strip('0') else '')
    return s, note

def ddc(s):
    try: return float(s)
    except: return None

def has(t, *words):
    return any(re.search(w, t) for w in words)

def subject(cls, title):
    t = title.lower(); d = ddc(cls)
    # Clear title signals first (also covers books with no class number)
    if has(t, r'\bact\b,? \d{4}', r'\bcode\b,? \d{4}', r'rules,? \d{4}', 'sanhita', 'adhiniyam', 'constitution of india',
           'criminal manual', 'hindu law', 'criminal law') and not has(t, 'ugc net', 'swamy'):
        return 'A'
    if has(t, 'ugc net', 'general knowledge', 'paper-i', 'paper-1'): return 'J'
    cyber = has(t, 'forensic', 'hack', 'malware', 'penetration', 'pentest', 'steganograph', 'cryptograph', 'crypto',
                'bitcoin', 'blockchain', 'cyber', 'scada', 'industrial control', 'incident', 'security', 'shellcode',
                'intrusion', 'osint', 'securing', 'intelligence investigation', 'open source intelligence', 'dark web', 'memory forensics',
                'reverse engineering', 'ida pro', 'watermark', 'network forensics', 'digital evidence', 'computer crime',
                'truth machine', 'lightning network', 'audit')
    digital = has(t, 'digital forensic', 'mobile', 'android', 'linux forensic', 'windows forensic', 'computer crime',
                  'cyber', 'digital evidence', 'multimedia', 'crypto', 'network forensic', 'malware', 'device forensic')
    if d is None:
        if has(t, 'medicinal chemistry'): return 'E'
        if has(t, 'serology', 'blood'): return 'D'
        if has(t, 'encyclopedia of forensic'): return 'D'
        if digital or cyber: return 'B'
        if has(t, 'international law'): return 'A'
        return '?'
    if d < 4:
        return 'B' if cyber else 'J'
    if d < 7:
        if 5.8 <= d < 5.9 or 6.6 <= d < 6.75: return 'B'
        if 6.75 <= d < 6.76: return 'C'
        return 'B' if cyber and not has(t, 'neural', 'learning with', 'scikit') else 'C'
    if d < 200:
        return 'D' if has(t, 'forensic') else 'J'
    if 306 <= d < 307: return 'J' if not has(t, 'surveillance') else 'A'
    if 320 <= d < 321: return 'H' if has(t, 'polity') else 'A'
    if 323 <= d < 324: return 'A'
    if 330 <= d < 334:
        if has(t, 'forensic', 'firearm'): return 'D'
        if has(t, 'genetic'): return 'F'
        return 'B' if cyber or has(t, 'truth machine', 'cryptocurrenc') else 'J'
    if 340 <= d < 350: return 'A'
    if 350 <= d < 360: return 'H'
    if 362 <= d < 363: return 'G'
    if 363 <= d < 364:
        if d < 363.25 or (363.3 <= d and not has(t, 'explosive')): return 'H'
        if digital: return 'B'
        if has(t, 'dna'): return 'F'
        if has(t, 'psycholog'): return 'G'
        return 'D'
    if 364 <= d < 365: return 'B' if has(t, 'dark web', 'tracers in the dark', 'cyber intelligence') else 'G'
    if d < 500: return 'J'
    if d < 600:
        return 'J' if 509 <= d < 510 else 'F'
    if d < 610: return 'J'
    if 610 <= d < 611: return 'A' if has(t, 'privacy', 'protection') else 'F'
    if 611 <= d < 614: return 'E'
    if 614 <= d < 615:
        if 614.12 <= d < 614.13 or has(t, 'dna', 'genetic'): return 'F'
        if 614.15 <= d < 614.16: return 'G'
        if 614.47 <= d < 614.48: return 'F'
        if has(t, 'criminalistics', 'introduction to forensic science', 'forensic sciences', r'^forensic science',
               'dead reckoning'):
            return 'D'
        return 'E'
    if 615 <= d < 616: return 'E'
    if 616 <= d < 617:
        if has(t, 'immunolog', 'microbiology'): return 'F'
        if has(t, 'sexual abuse'): return 'G'
        return 'E'
    if 620 <= d < 621: return 'F'
    if 623 <= d < 624 or 687 <= d < 688: return 'D'
    if 628 <= d < 629: return 'D' if has(t, 'forensic') else 'F'
    if 629 <= d < 630: return 'C'
    if 650 <= d < 651: return 'J'
    if 657 <= d < 659:
        if has(t, 'fraud'): return 'G'
        return 'B'
    if 660 <= d < 670: return 'D' if has(t, 'bomb', 'explosive') else 'F'
    if 770 <= d < 780: return 'D'
    if 800 <= d < 900: return 'K'
    if 920 <= d < 921: return 'K' if has(t, 'diary') else 'J'
    return '?'

THEMES = {
 'A': [('Bare Acts & Statutes (India)', [r'\bact\b,? \d{4}', r'\bcode\b,? \d{4}', r'rules,? \d{4}', 'constitution of india', 'criminal manual', 'hindu law', 'sanhita', 'adhiniyam', 'information technology act']),
       ('Cyber Law, AI & Technology Law', ['cyber', 'artificial intelligence', r'\bai\b', 'information technology', 'digital', 'machine', 'online court', 'electronic evidence', 'tallinn', 'copyright', 'competition', 'emotion']),
       ('Privacy & Data Protection', ['privacy', 'data protection', 'gdpr', 'surveillance', 'no place to hide']),
       ('Criminal Law & Evidence', ['criminal', 'crime', 'evidence', 'sentencing', 'genocide', 'hate speech', 'neurolaw']),
       ('Constitutional Law', ['constitution', 'human rights', 'india votes', 'separation of powers']),
       ('International, Air & Space Law', ['international', 'space', 'air navigation', 'aviation', 'arbitration', 'global justice']),
       ('Jurisprudence, Legal Theory & Research', ['.*'])],
 'B': [('Digital & Multimedia Forensics', ['digital forensics in the era', 'blockchain in digital forensics']),
       ('Cryptography, Blockchain & Cryptocurrency', ['crypt', 'blockchain', 'bitcoin', 'lightning', 'truth machine', 'watermark', 'steganograph']),
       ('Mobile & Android Forensics', ['mobile', 'android', 'handheld']),
       ('Malware Analysis & Reverse Engineering', ['malware', 'reverse', 'ida pro', 'memory forensics', 'shellcode']),
       ('Industrial Control Systems & SCADA Security', ['scada', 'industrial', 'control system']),
       ('IoT & Cloud Security', ['iot', 'internet of things', 'cloud', 'openstack', 'ccsp']),
       ('Incident Response, Audit & Governance', ['incident', 'audit', 'risk', 'continuity', 'compliance', 'pci', 'regulatory']),
       ('OSINT, Dark Web & Cyber Intelligence', ['open source intelligence', 'threat intelligence', 'cyber intelligence', 'dark web', 'tracers', 'osint']),
       ('Digital & Multimedia Forensics', ['forensic', 'investigat', 'evidence', 'windows', 'data hiding', 'image', 'multimedia', 'computer crime', 'cybercrime', 'cyber crime']),
       ('Network, Web & Application Security', ['.*'])],
 'C': [('Artificial Intelligence & Machine Learning', ['artificial intelligence', r'\bai\b', 'machine learning', 'neural', 'deep learning', 'superintelligence', 'life 3.0', 'keras', 'tensorflow', 'computer vision', 'opencv']),
       ('Biometrics', ['biometric', 'fingerprint']),
       ('Social Network Analysis & Data', ['social network']),
       ('Internet of Things & Emerging Technology', ['internet of things', 'iot', 'machine to machine', 'unmanned']),
       ('Programming, Operating Systems & Architecture', ['.*'])],
 'D': [('Crime Scene Investigation & Photography', ['photograph', 'crime scene documentation']),
       ('Fingerprints & Impression Evidence', ['fingerprint', 'friction ridge', 'footwear', 'ridge skin']),
       ('Questioned Documents & Handwriting', ['questioned document', 'document examination', 'examination of documents', 'handwriting', 'forgery']),
       ('Firearms, Ballistics & Explosives', ['firearm', 'fire arm', 'ballistic', 'gunshot', 'cartridge', 'explosive', 'bomb', 'ied']),
       ('Trace, Biological & Specialised Evidence', ['wildlife', 'hair', 'glass', 'paint', 'tool mark', 'botany', 'biology', 'serology', 'blood', 'wildlife', 'nuclear', 'environmental', 'microscopy', 'light', 'speaker', 'audio', 'art and illustration']),
       ('Crime Scene Investigation & Photography', ['crime scene', 'investigation', 'scene', 'rape', 'evidence found']),
       ('Forensic Science: Foundations & Laboratory', ['.*'])],
 'E': [('Forensic Medicine, Pathology & Death Investigation', ['medicine', 'jurisprudence', 'death', 'patholog', 'wound', 'medicolegal']),
       ('Forensic Toxicology', ['toxicolog', 'poison', 'drug testing']),
       ('Pharmacology, Pharmacy & Drugs', ['pharma', 'drug', 'medicinal', 'goodman', 'therapeutic', 'formulation', 'biomedical']),
       ('Forensic Anthropology & Odontology', ['anthropolog', 'odontolog', 'skeletal', 'dental']),
       ('Forensic Entomology', ['entomolog']),
       ('Anatomy, Physiology & Neuroscience', ['anatomy', 'physiology', 'neuroscience', 'genetics']),
       ('Forensic Medicine, Pathology & Death Investigation', ['.*'])],
 'F': [('Biochemistry, Bioinformatics & Biotechnology', ['biochemistry']),
       ('Forensic DNA & Genetics', ['dna', 'genetic', 'genom', 'gene', 'sequencing', 'phylogen']),
       ('Analytical & Forensic Chemistry', ['chemi', 'chemometric', 'chromatograph', 'analysis', 'analytical', 'spectroscop', 'vogel', 'electron microscopy', 'fuels', 'adulterant']),
       ('Microbiology & Immunology', ['microbiolog', 'immunolog', 'vaccine']),
       ('Biochemistry, Bioinformatics & Biotechnology', ['.*'])],
 'G': [('Forensic & Criminal Psychology', ['psycholog', 'psychiatr', 'neuro']),
       ('Cybercrime & Society', ['cyber', 'online offender']),
       ('Victimology', ['victim', 'sexual abuse', 'sex crimes']),
       ('Organised, White-collar & Wildlife Crime', ['organized', 'organised', 'white collar', 'criminal elite', 'fraud', 'trafficking']),
       ('Criminology & Crime Prevention', ['.*'])],
 'H': [('Central Government Rules & Manuals', ['swamy', 'fundamental rules', 'procurement']),
       ('National Security, Terrorism & Crisis Management', ['.*'])],
 'J': [('Competitive Exams (UGC NET & GK)', ['ugc', 'net/', 'general knowledge']),
       ('Research Methods & Knowledge Systems', ['research', 'knowledge system', 'online manifesto']),
       ('Self-help, Language & Biography', ['.*'])],
 'K': [('Mythology & Historical Fiction', ['suheldev', 'raavan', 'sita', 'lanka', 'ram -', 'meluha', 'vayuputra', 'nagas']),
       ('Contemporary Fiction & Memoir', ['.*'])],
}

def theme(rack, title):
    t = title.lower()
    for name, pats in THEMES[rack]:
        if any(re.search(p, t) for p in pats): return name
    return THEMES[rack][-1][0]

def num(v):
    if isinstance(v, float) and v.is_integer(): return int(v)
    return v

def suggest_book_no(author, title, publisher):
    who = (author or '').strip()
    if not who or who.lower() in ('commercial law',):
        who = (publisher or 'EBC').split(',')[-1].strip() if not author else author
    first = who.split(',')[0].split() if ',' in who else who.split()[-1:]
    surname = re.sub(r'[^A-Za-z]', '', first[0] if first else 'XXX')[:3].upper() or 'XXX'
    words = [w for w in re.findall(r'[A-Za-z]+', title) if w.lower() not in ('the', 'a', 'an', 'ebc', 's')]
    return f"{surname}/{(words[0][0] if words else 'X').upper()}"

def suggest_class(rack, title):
    t = title.lower()
    if rack == 'A':
        if has(t, 'information technology'): return '343.54'
        if has(t, 'nagarik suraksha'): return '345.5405'
        if has(t, 'nyaya sanhita', 'penal code', 'criminal'): return '345.54'
        if has(t, 'evidence'): return '347.5406'
        if has(t, 'constitution'): return '342.54'
        if has(t, 'international law'): return '341'
        return '348.54'
    if rack == 'J':
        return '378.1662' if has(t, 'ugc', 'net') else '030'
    if rack == 'B':
        return '363.256' if 'multimedia' in t else '005.8'
    if rack == 'D':
        return '363.25' if 'encyclopedia' in t else '363.2562'
    if rack == 'E':
        return '615.19'
    return ''

def load():
    ws = openpyxl.load_workbook(SRC).active
    books = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None: continue
        acc, author, title, ed, pub, year, cls, bno = r[:8]
        books.append(dict(acc=int(acc), author=(author or '').strip() if isinstance(author, str) else author,
                          title=str(title).strip(), ed=num(ed), pub=pub, year=num(year), cls_raw=cls,
                          bno=(str(bno).strip() if bno else '')))
    return books

def classify(books):
    key = lambda t: ' '.join(t.lower().replace(':', ' ').split())
    known = {}
    for b in books:
        c, note = norm_class(b['cls_raw'])
        b['cls'], b['notes'] = c, ([note] if note else [])
        if '/' in str(b['cls_raw'] or '') and not b['bno']:
            b['bno'] = '/'.join(str(b['cls_raw']).split('/')[1:]).strip('/')
        if c: known.setdefault(key(b['title']), (c, b['bno']))
    for b in books:
        b['cls_source'] = 'Catalogue'
        if not b['cls'] and key(b['title']) in known:
            b['cls'], bno = known[key(b['title'])]
            b['bno'] = b['bno'] or bno
            b['cls_source'] = 'Copied from another copy of the same title'
        b['rack'] = subject(b['cls'], b['title'])
        if not b['cls']:
            b['cls'] = suggest_class(b['rack'], b['title'])
            b['cls_source'] = 'Suggested from the title: please verify'
        if not b['bno']:
            b['bno'] = suggest_book_no(b['author'] if isinstance(b['author'], str) else '', b['title'], b['pub'])
            b['notes'].append('Book No. suggested: please verify')
        b['theme'] = theme(b['rack'], b['title'])
        if b['theme'].startswith('Bare Acts') and str(b['author'] or '').strip() not in ('', 'EBC', 'Commercial law'):
            t = b['title'].lower()
            b['theme'] = 'Constitutional Law' if has(t, 'constitution', 'human rights') else 'Criminal Law & Evidence'
        b['barcode'] = f"NFSUBBS{b['acc']:05d}"
    return books

if __name__ == '__main__':
    books = classify(load())
    c = collections.Counter(b['rack'] for b in books)
    print({k: c[k] for k in sorted(c)})
    for r in sorted(c):
        tc = collections.Counter(b['theme'] for b in books if b['rack'] == r)
        print(r, SUBJECTS.get(r, ('?',))[0], dict(tc))
    json.dump(books, open(sys.argv[2], 'w'), default=str)
