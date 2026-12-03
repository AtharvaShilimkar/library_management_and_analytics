#!/usr/bin/env python3
"""Generate a realistic synthetic dataset for the Library Management & Analytics System (MySQL).
Run:  python3 generate_dataset.py   (needs catalog.py next to it; writes CSVs, README.md, import_data.sql, schema.sql)"""
import csv, os, random, math, collections, datetime as dt, unicodedata, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catalog import CATALOG

SEED = 20260930
OUT = os.path.dirname(os.path.abspath(__file__))
START, ASOF = dt.date(2024, 1, 1), dt.date(2026, 9, 30)
TD = dt.timedelta
MAXD = dt.date.max

CATS = [('F', 'Fiction'), ('H', 'History'), ('P', 'Philosophy'), ('E', 'Economics'), ('Ps', 'Psychology'),
        ('S', 'Science'), ('B', 'Biography'), ('Po', 'Politics'), ('SH', 'Self-Help'), ('T', 'Technology'),
        ('M', 'Mystery'), ('TR', 'Travel'), ('SF', 'Science Fiction'), ('FA', 'Fantasy'), ('PD', 'Poetry & Drama'),
        ('R', 'Religion & Spirituality'), ('G', 'Geography'), ('EN', 'Environment'), ('BM', 'Business & Management'),
        ('MA', 'Mathematics'), ('SO', 'Sociology'), ('AR', 'Art & Design'), ('HF', 'Health & Fitness')]
QUOTA = dict(F=126, H=42, P=36, E=34, Ps=32, S=36, B=30, Po=30, SH=25, T=25, M=20, TR=15, SF=6, FA=7, PD=6, R=6,
             G=4, EN=4, BM=4, MA=3, SO=4, AR=2, HF=3)
assert sum(QUOTA.values()) == 500

# ------------------------------------------------------------------ catalog selection
items = []
for n, line in enumerate(l for l in CATALOG.strip().splitlines() if l.strip()):
    author, cat, rest = [x.strip() for x in line.split('|', 2)]
    for k, it in enumerate(rest.split(';')):
        p = [x.strip() for x in it.split('^')]
        title = p[0]; must = title.startswith('!'); title = title.lstrip('!')
        items.append(dict(author=author, title=title, year=int(p[1]), cat=p[2] if len(p) > 2 else cat,
                          must=must, order=n * 100 + k))
assert len({i['title'] for i in items}) == len(items), 'duplicate titles'
atotal = collections.Counter(i['author'] for i in items)
chosen = []
for code, q in QUOTA.items():
    pool = [i for i in items if i['cat'] == code]
    must = [i for i in pool if i['must']]
    rest = sorted([i for i in pool if not i['must']], key=lambda i: (-atotal[i['author']], i['order']))
    sel = (must + rest)[:q]
    assert len(sel) == q, (code, len(pool), q)
    chosen += sel
authors = sorted({i['author'] for i in chosen})
print('books', len(chosen), 'authors', len(authors))
assert len(chosen) == 500 and 150 <= len(authors) <= 250, len(authors)
author_id = {a: n + 1 for n, a in enumerate(authors)}
cat_id = {c: n + 1 for n, (c, _) in enumerate(CATS)}
cat_name = dict(CATS)

rng = random.Random(SEED)
rng.shuffle(chosen)

# ------------------------------------------------------------------ ISBNs (valid check digit, synthetic)
IN_AUTH = {'R.K. Narayan', 'Ruskin Bond', 'Chetan Bhagat', 'Premchand', 'Khushwant Singh', 'Sudha Murty', 'Amish Tripathi',
           'A.P.J. Abdul Kalam', 'Ramachandra Guha', 'Romila Thapar', 'Bipan Chandra', 'Shashi Tharoor', 'Devdutt Pattanaik',
           'Rujuta Diwekar', 'Gaur Gopal Das', 'Shiv Khera', 'Sadhguru', 'Arvind Panagariya', 'Kaushik Basu', 'Mulk Raj Anand',
           'Sanjeev Sanyal', 'Manu S. Pillai', 'Jawaharlal Nehru', 'M.K. Gandhi', 'B.R. Ambedkar', 'Rabindranath Tagore'}
used_isbn = set()
def make_isbn(author):
    while True:
        if author in IN_AUTH and rng.random() < 0.7:
            g = rng.choice(['93', '81'])
        else:
            g = rng.choices(['0', '1'], weights=[0.65, 0.35])[0]
        body = '978' + g + ''.join(rng.choice('0123456789') for _ in range(9 - len(g) + 0))
        body = body[:12]
        chk = (10 - sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(body)) % 10) % 10
        digits = body + str(chk)
        reg = 2 if len(g) == 2 else rng.choice([2, 3])
        s = f"{digits[:3]}-{g}-{digits[3 + len(g):3 + len(g) + reg]}-{digits[3 + len(g) + reg:12]}-{digits[12]}"
        if s not in used_isbn:
            used_isbn.add(s); return s

books = []
for n, it in enumerate(chosen):
    books.append(dict(book_id=n + 1, title=it['title'], author=it['author'], author_id=author_id[it['author']],
                      cat=it['cat'], category_id=cat_id[it['cat']], year=it['year'], isbn=make_isbn(it['author'])))
NB = len(books)

# ------------------------------------------------------------------ popularity
CAT_BASE = dict(F=1.3, M=1.4, FA=1.5, SF=1.1, SH=1.4, Ps=1.2, T=1.1, B=1.0, H=1.0, Po=0.85, E=0.9, P=0.75, S=0.95,
                TR=0.7, PD=0.6, R=0.7, G=0.55, EN=0.6, BM=0.9, MA=0.5, SO=0.55, AR=0.45, HF=0.8)
FAME = {'J.K. Rowling': 3.2, 'Paulo Coelho': 1.8, 'Chetan Bhagat': 2.4, 'George Orwell': 1.8, 'Agatha Christie': 2.0,
        'Dan Brown': 2.2, 'Yuval Noah Harari': 2.4, 'James Clear': 2.6, 'A.P.J. Abdul Kalam': 2.0, 'Ruskin Bond': 1.7,
        'Khaled Hosseini': 1.7, 'Sudha Murty': 1.6, 'Robin Sharma': 1.6, 'Stephen Hawking': 1.6, 'Dale Carnegie': 1.5,
        'Napoleon Hill': 1.3, 'Robert Kiyosaki': 1.5, 'Malcolm Gladwell': 1.5, 'Daniel Kahneman': 1.5,
        'Arthur Conan Doyle': 1.5, 'J.R.R. Tolkien': 1.9, 'Haruki Murakami': 1.4, 'Jane Austen': 1.4, 'Mark Manson': 1.5,
        'Cal Newport': 1.4, 'Amish Tripathi': 2.0, 'R.K. Narayan': 1.3, 'Carl Sagan': 1.2, 'Stephen R. Covey': 1.3,
        'Rhonda Byrne': 1.2, 'Eckhart Tolle': 1.2, 'Ryan Holiday': 1.2, 'Ramachandra Guha': 1.2, 'Amartya Sen': 1.2,
        'William Dalrymple': 1.2, 'Isaac Asimov': 1.2, 'Frank Herbert': 1.4, 'Douglas Adams': 1.3,
        'Fyodor Dostoevsky': 1.3, 'Albert Camus': 1.2, 'John Grisham': 1.4, 'Sidney Sheldon': 1.3, 'Jeffrey Archer': 1.2,
        'Walter Isaacson': 1.2, 'Nassim Nicholas Taleb': 1.3, 'Peter Thiel': 1.3, 'Michael Lewis': 1.1}
TITLE_BOOST = {'Atomic Habits': 1.3, "Harry Potter and the Philosopher's Stone": 1.3, 'Rich Dad Poor Dad': 1.3,
               'Sapiens': 1.4, 'The Alchemist': 1.3, 'Nineteen Eighty-Four': 1.3, 'Wings of Fire': 1.4,
               'Five Point Someone': 1.3, 'The Da Vinci Code': 1.2, "Thinking, Fast and Slow": 1.2, 'Dune': 1.2}
pop = []
for b in books:
    w = CAT_BASE[b['cat']] * FAME.get(b['author'], 1.0) * TITLE_BOOST.get(b['title'], 1.0) * rng.lognormvariate(0, 0.9)
    pop.append(w)
low = sorted(range(NB), key=lambda i: pop[i])[:200]
ZERO = set(rng.sample(low, 27))
for i in ZERO: pop[i] = 0.0
rank = sorted(range(NB), key=lambda i: -pop[i])
rank_of = {b: r for r, b in enumerate(rank)}

# ------------------------------------------------------------------ copies
copies = []; copies_of = collections.defaultdict(list)
for b in range(NB):
    r = rank_of[b]
    if r < 50:
        n = round(10 - 5 * r / 49 + rng.uniform(-1, 1)); n = min(10, max(5, n))
    elif r < 350:
        n = round(5 - 3 * (r - 50) / 299 + rng.uniform(-0.8, 0.8)); n = min(5, max(2, n))
    else:
        n = 1 if rng.random() < 0.55 else 2
    if rng.random() < 0.06: n = max(1, n + rng.choice([-1, 1]))
    for _ in range(n):
        cid = len(copies) + 1
        copies.append(dict(copy_id=cid, book=b)); copies_of[b].append(cid)
NC = len(copies)
print('copies', NC)

# flag damaged / lost copies (retired from circulation on a date; only if last loan ends up returned)
cw_flag = [pop[c['book']] + 0.05 for c in copies]
flag_ids = set()
while len(flag_ids) < 68:
    flag_ids.add(rng.choices(range(NC), weights=cw_flag)[0] + 1)
flag_ids = sorted(flag_ids)
flagged = {}
for k, cid in enumerate(flag_ids):
    flagged[cid] = ('Damaged' if k < 42 else 'Lost', START + TD(days=rng.randint(240, (ASOF - START).days - 14)))

# ------------------------------------------------------------------ members
G = {
 'MAH': (['Aarav', 'Rohan', 'Siddharth', 'Omkar', 'Prathamesh', 'Sanket', 'Tejas', 'Yash', 'Aditya', 'Swapnil', 'Nikhil', 'Saurabh', 'Amey', 'Chinmay', 'Rushikesh'],
         ['Sneha', 'Pooja', 'Aishwarya', 'Rutuja', 'Snehal', 'Apurva', 'Gauri', 'Shruti', 'Pranali', 'Manasi', 'Kalyani', 'Neha', 'Vaishnavi', 'Madhuri', 'Ketaki'],
         ['Deshmukh', 'Patil', 'Kulkarni', 'Joshi', 'Pawar', 'Shinde', 'Jadhav', 'More', 'Gaikwad', 'Bhosale', 'Sawant', 'Kadam', 'Chavan', 'Naik', 'Phadke', 'Gokhale', 'Apte', 'Thakur'], .27),
 'GUJ': (['Jay', 'Dhruv', 'Harsh', 'Krish', 'Meet', 'Parth', 'Jainam', 'Kunal', 'Mihir', 'Vivek', 'Darshan', 'Rajat'],
         ['Khushi', 'Riya', 'Jhanvi', 'Hetal', 'Mansi', 'Nidhi', 'Dhara', 'Bhavna', 'Krupa', 'Payal', 'Hiral', 'Ishita'],
         ['Shah', 'Mehta', 'Patel', 'Desai', 'Doshi', 'Gandhi', 'Parikh', 'Modi', 'Trivedi', 'Agarwal', 'Jain', 'Bhatt', 'Sheth', 'Kothari', 'Zaveri', 'Gupta', 'Maheshwari'], .12),
 'NOR': (['Aryan', 'Rahul', 'Vikram', 'Ankit', 'Mohit', 'Gaurav', 'Varun', 'Harpreet', 'Manish', 'Abhishek', 'Karan', 'Rajesh', 'Sandeep', 'Tarun'],
         ['Priya', 'Anjali', 'Simran', 'Kavita', 'Ritu', 'Neetu', 'Divya', 'Nisha', 'Shweta', 'Komal', 'Pallavi', 'Jasleen', 'Preeti'],
         ['Sharma', 'Verma', 'Singh', 'Kapoor', 'Malhotra', 'Chopra', 'Arora', 'Bansal', 'Mishra', 'Tiwari', 'Yadav', 'Chauhan', 'Saxena', 'Kohli', 'Sethi', 'Bajaj', 'Bhatia', 'Grover'], .18),
 'SOU': (['Arjun', 'Karthik', 'Vignesh', 'Suresh', 'Ramesh', 'Venkat', 'Anirudh', 'Harish', 'Naveen', 'Sanjay', 'Vijay', 'Deepak'],
         ['Lakshmi', 'Divya', 'Meera', 'Anitha', 'Kavya', 'Swathi', 'Deepika', 'Padma', 'Gayathri', 'Nandini', 'Revathi', 'Sowmya'],
         ['Iyer', 'Iyengar', 'Nair', 'Menon', 'Pillai', 'Reddy', 'Rao', 'Naidu', 'Krishnan', 'Subramanian', 'Raghavan', 'Narayanan', 'Kumar', 'Varma', 'Shetty', 'Hegde', 'Bhat', 'Gowda'], .14),
 'BEN': (['Soumya', 'Arnab', 'Sourav', 'Debashish', 'Rajarshi', 'Anirban', 'Subhajit', 'Abir'],
         ['Sreya', 'Ritika', 'Moumita', 'Debjani', 'Tanushree', 'Ipsita', 'Mitali', 'Sohini'],
         ['Banerjee', 'Chatterjee', 'Mukherjee', 'Ghosh', 'Das', 'Sen', 'Bose', 'Chakraborty', 'Dutta', 'Roy', 'Sarkar', 'Bhattacharya'], .05),
 'MUS': (['Imran', 'Faisal', 'Zaid', 'Arif', 'Salman', 'Irfan', 'Tariq', 'Farhan', 'Aamir', 'Sameer', 'Rehan', 'Danish'],
         ['Ayesha', 'Fatima', 'Zoya', 'Sana', 'Nazia', 'Rukhsar', 'Aaliya', 'Shabnam', 'Mehnaz', 'Hina', 'Sumaiya', 'Farah'],
         ['Khan', 'Ansari', 'Sheikh', 'Qureshi', 'Siddiqui', 'Shaikh', 'Pathan', 'Mirza', 'Ahmed', 'Hussain', 'Syed', 'Memon'], .09),
 'CHR': (['Joseph', 'Aaron', 'Dominic', 'Clifford', 'Nelson', 'Ryan', 'Mark', 'Cyril', 'Brendan', 'Wilson'],
         ['Mary', 'Sheryl', 'Maria', 'Priscilla', 'Jennifer', 'Natasha', 'Rosemary', 'Cheryl', 'Glenda', 'Anita'],
         ["D'Souza", 'Fernandes', 'Pereira', 'Rodrigues', 'Gomes', 'Lobo', 'Mascarenhas', 'Menezes', 'Dias', 'Pinto', 'Braganza', 'Colaco'], .06),
 'INT': (['Daniel', 'Lucas', 'Oliver', 'Ethan', 'Mateo', 'Hiroshi', 'Kenji', 'Liam', 'Noah', 'Omar', 'Sven'],
         ['Emily', 'Sofia', 'Emma', 'Chloe', 'Yuki', 'Mei', 'Hannah', 'Isabella', 'Leila', 'Amira', 'Anna', 'Sara'],
         ['Carter', 'Silva', 'Nguyen', 'Kim', 'Tanaka', 'Rossi', 'Schmidt', 'Novak', 'Haddad', 'Fischer', 'Larsen', "O'Connor"], .09)}
ARCH = {'engineering student': ({'T': 4, 'MA': 1.5, 'S': 2, 'SH': 2, 'BM': 1, 'F': 1.5, 'M': 1, 'SF': 1, 'B': 1, 'E': .5}, .22),
        'humanities student': ({'H': 3, 'Po': 2.5, 'E': 2, 'P': 2, 'SO': 1.5, 'F': 2, 'PD': 1, 'R': .5, 'B': 1}, .22),
        'casual reader': ({'F': 4, 'M': 3, 'FA': 2, 'SF': 1.5, 'SH': 2, 'TR': 1.5, 'B': 1, 'PD': .5, 'HF': 1}, .26),
        'professional': ({'BM': 2, 'E': 2.5, 'SH': 2.5, 'B': 2, 'Ps': 2.5, 'T': 1.5, 'Po': 1, 'HF': 1, 'H': 1}, .15),
        'senior/retired': ({'R': 3, 'H': 2.5, 'B': 2, 'P': 2, 'F': 2, 'PD': 1.5, 'TR': 1.5, 'Po': 1, 'EN': .5, 'G': .5}, .15)}
MONTHW = {2024: [40, 18, 10, 8, 5, 8, 30, 24, 12, 8, 6, 4], 2025: [16, 8, 6, 5, 3, 8, 20, 16, 8, 6, 4, 3],
          2026: [10, 6, 4, 3, 2, 6, 13, 10, 5]}
def slug(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())
mon_list = [(y, m + 1) for y in MONTHW for m in range(len(MONTHW[y]))]
mon_w = [MONTHW[y][m - 1] for y, m in mon_list]
NM = 400
mem_raw = []; used_names = set(); used_email = set(); used_phone = set()
DOM = ['gmail.com'] * 58 + ['yahoo.co.in'] * 8 + ['yahoo.com'] * 4 + ['outlook.com'] * 12 + ['hotmail.com'] * 3 + \
      ['rediffmail.com'] * 4 + ['protonmail.com'] * 3 + ['icloud.com'] * 3
for _ in range(NM):
    gk = rng.choices(list(G), weights=[G[k][3] for k in G])[0]
    male = rng.random() < 0.5
    while True:
        first = rng.choice(G[gk][0] if male else G[gk][1]); last = rng.choice(G[gk][2])
        if (first, last) not in used_names: used_names.add((first, last)); break
    f, l = slug(first), slug(last)
    while True:
        loc = rng.choice([f"{f}.{l}", f"{f}{l}", f"{f}_{l}", f"{l}.{f}", f"{f}.{l}{rng.randint(1, 99)}",
                          f"{f}{l}{rng.randint(1, 999)}", f"{f}{rng.randint(1985, 2007)}", f"{f[0]}{l}{rng.randint(1, 99)}"])
        em = f"{loc}@{rng.choice(DOM)}"
        if em not in used_email: used_email.add(em); break
    while True:
        num = rng.choices('6789', weights=[5, 25, 30, 40])[0] + ''.join(rng.choice('0123456789') for _ in range(9))
        if gk == 'INT' and rng.random() < 0.5:
            ph = rng.choice(['+1', '+44', '+61', '+49']) + str(rng.randint(2, 9)) + ''.join(rng.choice('0123456789') for _ in range(9))
        else:
            ph = ('+91' + num) if rng.random() < 0.55 else num
        if ph not in used_phone: used_phone.add(ph); break
    y, m = rng.choices(mon_list, weights=mon_w)[0]
    ndays = (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.date(y, m, 1)).days
    j = dt.date(y, m, rng.randint(1, ndays))
    if j > ASOF: j = ASOF
    if j.weekday() == 6: j += TD(days=1) if j < ASOF else TD(days=-1)
    mem_raw.append(dict(name=f"{first} {last}", email=em, phone=ph, join=j))
mem_raw.sort(key=lambda m: m['join'])
TIERS = ['very_frequent', 'frequent', 'occasional', 'rare']
RATE = dict(very_frequent=8.0, frequent=3.5, occasional=1.2, rare=0.3)
CHRON = dict(very_frequent=.12, frequent=.10, occasional=.06, rare=.04)
EXAM_CATS = {'T', 'MA', 'E', 'BM', 'S'}
members = []
for n, m in enumerate(mem_raw):
    tier = rng.choices(TIERS, weights=[.10, .25, .40, .25])[0]
    an = rng.choices(list(ARCH), weights=[ARCH[k][1] for k in ARCH])[0]
    aw = ARCH[an][0]; cats = list(aw)
    favs = []
    while len(favs) < 3:
        c = rng.choices(cats, weights=[aw[x] for x in cats])[0]
        if c not in favs: favs.append(c)
    chronic = rng.random() < CHRON[tier]
    late_p = rng.uniform(0.35, 0.7) if chronic else min(0.4, rng.betavariate(1.2, 12))
    boost = {favs[0]: 5, favs[1]: 3, favs[2]: 2}
    w = [pop[b] * (1 + boost.get(books[b]['cat'], 0)) for b in range(NB)]
    wx = [w[b] * (1.35 if books[b]['cat'] in EXAM_CATS else 1) for b in range(NB)]
    cum = lambda v: [sum(v[:i + 1]) for i in range(len(v))]
    acc = lambda v: list(__import__('itertools').accumulate(v))
    members.append(dict(id=n + 1, **m, tier=tier, arch=an, favs=favs, chronic=chronic, late_p=late_p,
                        rate=RATE[tier] * rng.lognormvariate(0, 0.3), cw=acc(w), cwx=acc(wx)))

# ------------------------------------------------------------------ companions (frequently-borrowed-together structure)
by_title = {b['title']: i for i, b in enumerate(books)}
AFF = [['Sapiens', 'Homo Deus', '21 Lessons for the 21st Century'],
       ['Nineteen Eighty-Four', 'Animal Farm', 'Brave New World'],
       ['Thinking, Fast and Slow', 'Predictably Irrational', 'Misbehaving', 'Nudge', 'Freakonomics'],
       ['Atomic Habits', 'Deep Work', 'Mindset', 'Grit', 'The Power of Habit'],
       ['Dune', 'Foundation', "The Hitchhiker's Guide to the Galaxy", 'Fahrenheit 451'],
       ['Introduction to Algorithms', 'Clean Code', 'Designing Data-Intensive Applications', 'The Pragmatic Programmer'],
       ['Python for Data Analysis', 'Learning SQL', 'MySQL Crash Course', 'Automate the Boring Stuff with Python'],
       ['Poor Economics', 'Development as Freedom', 'Why Nations Fail', 'Capital in the Twenty-First Century'],
       ['A Brief History of Time', 'Cosmos', 'The Selfish Gene', 'Surely You\'re Joking, Mr. Feynman!'],
       ['Wings of Fire', 'Ignited Minds', 'India 2020', 'Turning Points'],
       ['Rich Dad Poor Dad', 'Think and Grow Rich', 'The Psychology of Money', 'The 7 Habits of Highly Effective People'],
       ['The Da Vinci Code', 'Angels & Demons', 'Murder on the Orient Express', 'The Adventures of Sherlock Holmes'],
       ['Crime and Punishment', 'The Brothers Karamazov', 'The Stranger', 'Notes from Underground'],
       ['India After Gandhi', 'The Anarchy', 'Early India', 'The Discovery of India'],
       ['Five Point Someone', '2 States', 'The White Tiger', 'The Blue Umbrella'],
       ['Prisoners of Geography', 'The Revenge of Geography', 'Guns, Germs, and Steel', 'The Silk Roads']]
comp = collections.defaultdict(set)
for grp in AFF:
    ids = [by_title[t] for t in grp if t in by_title and pop[by_title[t]] > 0]
    for a in ids:
        comp[a].update(x for x in ids if x != a)
by_author = collections.defaultdict(list)
for i, b in enumerate(books): by_author[b['author']].append(i)
for a, ids in by_author.items():
    ids = [i for i in ids if pop[i] > 0]
    for i in ids: comp[i].update(x for x in ids if x != i)
comp = {k: sorted(v) for k, v in comp.items()}
cat_books = collections.defaultdict(list)
for i, b in enumerate(books):
    if pop[i] > 0: cat_books[b['cat']].append(i)
cat_cum = {}
for c, ids in cat_books.items():
    s = 0; cu = []
    for i in ids: s += pop[i]; cu.append(s)
    cat_cum[c] = cu

# ------------------------------------------------------------------ calendar
HOL = {dt.date(y, 1, 26) for y in (2024, 2025, 2026)} | {dt.date(y, 8, 15) for y in (2024, 2025, 2026)} | \
      {dt.date(y, 10, 2) for y in (2024, 2025, 2026)} | {dt.date(y, 12, 25) for y in (2024, 2025)} | \
      {dt.date(2024, 11, 1), dt.date(2025, 10, 21), dt.date(2024, 3, 25), dt.date(2025, 3, 14), dt.date(2026, 3, 4),
       dt.date(2024, 9, 7), dt.date(2025, 8, 27), dt.date(2026, 9, 14)}
SEASON = {1: 1.0, 2: 1.1, 3: 1.25, 4: 1.3, 5: 0.8, 6: 0.65, 7: 0.95, 8: 1.1, 9: 1.15, 10: 0.95, 11: 1.2, 12: 1.3}
jdates = [m['join'] for m in members]
import bisect
days, dweights = [], []
d = START
while d <= ASOF:
    if d.weekday() != 6 and d not in HOL:
        nj = bisect.bisect_right(jdates, d)
        days.append(d); dweights.append(SEASON[d.month] * (0.65 if d.weekday() == 5 else 1.0) * math.sqrt(nj / NM))
    d += TD(days=1)

LATE_MULT = dict(T=1.5, MA=1.4, P=1.2, S=1.1, E=1.1, Po=1.0, F=0.9, M=0.85, SH=0.8, FA=0.9, SF=0.95, Ps=1.0, B=0.95,
                 H=1.05, TR=0.9, PD=0.9, R=0.9, G=1.0, EN=1.0, BM=1.0, SO=1.0, AR=0.9, HF=0.9)
REFCAT = {'T', 'MA', 'S', 'BM', 'E', 'Ps', 'SO'}; LITCAT = {'F', 'M', 'SF', 'FA', 'PD'}
TIER_NB = dict(very_frequent=[.45, .30, .25], frequent=[.60, .28, .12], occasional=[.75, .20, .05], rare=[.90, .09, .01])

def simulate(V, seed):
    r = random.Random(seed)
    vdates = sorted(r.choices(days, weights=dweights, k=V))
    busy = [dt.date.min] * (NC + 1)
    open_l = collections.defaultdict(list)
    loans = []; ptr = 0; elig = []; elig_w = []
    def pick_copy(b, d):
        cand = [c for c in copies_of[b] if busy[c] < d and not (c in flagged and d >= flagged[c][1])]
        if not cand: return None
        return r.choices(cand, weights=[1 / (1 + 0.12 * copies_of[b].index(c)) for c in cand])[0]
    for d in vdates:
        while ptr < NM and members[ptr]['join'] <= d:
            elig.append(members[ptr]); elig_w.append(members[ptr]['rate']); ptr += 1
        if not elig: continue
        exam = d.month in (3, 4, 11, 12)
        for _ in range(4):
            m = r.choices(elig, weights=elig_w)[0]
            ol = [x for x in open_l[m['id']] if x[0] >= d]; open_l[m['id']] = ol
            if len(ol) < 5: break
        else:
            continue
        nb = r.choices((1, 2, 3), weights=TIER_NB[m['tier']])[0]
        wanted = [r.choices(range(NB), cum_weights=m['cwx'] if exam else m['cw'])[0]]
        for _ in range(nb - 1):
            base = r.choice(wanted)
            if r.random() < 0.55 and comp.get(base):
                wanted.append(r.choice(comp[base]))
            else:
                c = books[wanted[0]]['cat']
                wanted.append(cat_books[c][r.choices(range(len(cat_books[c])), cum_weights=cat_cum[c])[0]])
        wanted = list(dict.fromkeys(wanted))
        for b in wanted:
            if len(open_l[m['id']]) >= 5: break
            if any(x[1] == b for x in open_l[m['id']]): continue
            c = pick_copy(b, d)
            if c is None and r.random() < 0.4:
                cc = books[b]['cat']
                b2 = cat_books[cc][r.choices(range(len(cat_books[cc])), cum_weights=cat_cum[cc])[0]]
                if not any(x[1] == b2 for x in open_l[m['id']]):
                    c = pick_copy(b2, d); b = b2
            if c is None: continue
            cat = books[b]['cat']
            if cat in REFCAT: per = r.choices([7, 14, 21, 28], weights=[.10, .35, .45, .10])[0]
            elif cat in LITCAT: per = r.choices([7, 14, 21], weights=[.20, .60, .20])[0]
            else: per = r.choices([7, 14, 21, 28], weights=[.15, .50, .30, .05])[0]
            if r.random() < 0.06: per = r.choice([10, 15, 30])
            due = d + TD(days=per)
            if due.weekday() == 6: due += TD(days=1)
            p = min(0.85, m['late_p'] * LATE_MULT[cat] * (1.3 if d.month in (5, 6) else 1.0))
            if r.random() < p:
                cls = r.choices(range(4), weights=[.40, .40, .16, .04] if m['chronic'] else [.60, .30, .085, .015])[0]
                lo, hi = [(1, 7), (8, 30), (31, 90), (91, 180)][cls]
                ld = min(hi, max(lo, int(r.triangular(lo, hi + 0.99, lo + (hi - lo) * 0.3))))
                ret = due + TD(days=ld)
            else:
                if r.random() < 0.40: ret = due
                else:
                    n = 0
                    while r.random() > 0.4: n += 1
                    ret = due - TD(days=min(per - 1, 1 + n))
            if ret.weekday() == 6: ret += TD(days=1)
            if ret <= d: ret = d + TD(days=1)
            if ret.weekday() == 6: ret += TD(days=1)
            if ret > ASOF:
                busy[c] = MAXD; rd = None; rec = MAXD
            else:
                busy[c] = ret; rd = ret; rec = ret
            open_l[m['id']].append((rec, b))
            loans.append(dict(copy=c, member=m['id'], book=b, issue=d, due=due, ret=rd))
    return loans, busy

V = 5300
for _ in range(10):
    loans, busy = simulate(V, SEED + 7)
    n = len(loans)
    print('V', V, '->', n)
    if abs(n - 8000) <= 40: break
    V = int(V * 8000 / n)
loans.sort(key=lambda l: (l['issue'], l['copy']))
for i, l in enumerate(loans): l['loan_id'] = i + 1

# ------------------------------------------------------------------ copy statuses
status = {}
for c in copies:
    cid = c['copy_id']
    if busy[cid] == MAXD: status[cid] = 'Borrowed'
    elif cid in flagged: status[cid] = flagged[cid][0]
    else: status[cid] = 'Available'

# ------------------------------------------------------------------ fines
fr = random.Random(SEED + 11)
mem_by_id = {m['id']: m for m in members}
def amount(days):
    for lo, hi, a, b, step, noise in [(1, 5, 10, 50, 10, 10), (6, 15, 50, 150, 10, 20), (16, 30, 150, 300, 10.7, 30),
                                      (31, 60, 300, 600, 10, 50), (61, 10**6, 600, 1500, 8, 100)]:
        if lo <= days <= hi:
            base = a + (days - lo) * step if lo > 1 else 10 + (days - 1) * 10
            v = fr.uniform(base - noise, base + noise)
            v = min(b, max(a, v))
            if days > 150: v = min(2000, v + fr.uniform(0, 400))
            return round(v / 5) * 5
fines = []
for l in loans:
    if l['ret'] and l['ret'] > l['due']:
        ld = (l['ret'] - l['due']).days
        p = {1: .55, 2: .85}.get(ld, .95)
        if fr.random() > p: continue
        l['late_days'] = ld
        amt = amount(ld)
        age = (ASOF - l['ret']).days
        pp = 0.85 if age > 180 else 0.76 if age > 60 else 0.5
        if mem_by_id[l['member']]['chronic']: pp *= 0.75
        paid = fr.random() < pp
        pdate = None
        if paid:
            u = fr.random()
            delay = 0 if u < .45 else fr.randint(1, 7) if u < .75 else fr.randint(8, 45)
            pdate = l['ret'] + TD(days=delay)
            if pdate > ASOF: paid = False; pdate = None
        fines.append(dict(fine_id=len(fines) + 1, loan_id=l['loan_id'], amount=amt,
                          paid_status='Paid' if paid else 'Unpaid', paid_date=pdate))
print('fines', len(fines), 'paid%', round(100 * sum(f['paid_status'] == 'Paid' for f in fines) / len(fines), 1))

# ------------------------------------------------------------------ validation
def check(cond, msg):
    print(('PASS ' if cond else 'FAIL ') + msg)
    if not cond: raise SystemExit('validation failed: ' + msg)
iso = lambda x: x.isoformat() if x else ''
check(len(books) == 500, 'exactly 500 books')
for name, rows, key in [('authors', authors, None)]: pass
check(len({b['book_id'] for b in books}) == 500 and len({c['copy_id'] for c in copies}) == NC and
      len({m['id'] for m in members}) == NM and len({l['loan_id'] for l in loans}) == len(loans) and
      len({f['fine_id'] for f in fines}) == len(fines), 'no duplicate primary keys')
check(len({b['isbn'] for b in books}) == 500, 'no duplicate ISBNs')
check(len({m['email'] for m in members}) == NM, 'no duplicate member emails')
check(len({c['name'] for c in [dict(name=b['title']) for b in books]}) == 500, 'unique titles')
check(all(b['author_id'] in range(1, len(authors) + 1) and b['category_id'] in range(1, len(CATS) + 1) for b in books),
      'books -> authors/categories FKs valid')
check(all(c['book'] in range(NB) for c in copies), 'book_copies -> books FK valid')
loan_ids = {l['loan_id'] for l in loans}
check(all(1 <= l['copy'] <= NC and 1 <= l['member'] <= NM for l in loans), 'loans -> copies/members FKs valid')
check(all(f['loan_id'] in loan_ids for f in fines), 'fines -> loans FK valid (no orphan fines)')
check(len({f['loan_id'] for f in fines}) == len(fines), 'one fine per loan at most')
check(all(START <= l['issue'] <= ASOF and l['due'] >= l['issue'] and (l['ret'] is None or (l['issue'] <= l['ret'] <= ASOF))
          for l in loans), 'valid dates, due>=issue, return>=issue, nothing in the future')
jd = {m['id']: m['join'] for m in members}
check(all(l['issue'] >= jd[l['member']] for l in loans), 'no loan before member join_date')
check(all(START <= m['join'] <= ASOF for m in members), 'join dates within range')
lm = {l['loan_id']: l for l in loans}
check(all(lm[f['loan_id']]['ret'] and lm[f['loan_id']]['ret'] > lm[f['loan_id']]['due'] for f in fines), 'every fine belongs to an overdue returned loan')
check(all((f['paid_status'] == 'Paid') == (f['paid_date'] is not None) for f in fines), 'paid_date set iff Paid')
check(all(f['paid_date'] is None or lm[f['loan_id']]['ret'] <= f['paid_date'] <= ASOF for f in fines), 'paid_date between return and today')
per_copy = collections.defaultdict(list)
for l in loans: per_copy[l['copy']].append(l)
ok = True
for cid, ls in per_copy.items():
    ls.sort(key=lambda l: l['issue'])
    for a, b in zip(ls, ls[1:]):
        if a['ret'] is None or b['issue'] <= a['ret']: ok = False
check(ok, 'no copy has overlapping/simultaneous loans')
active = {l['copy'] for l in loans if l['ret'] is None}
check(active == {c for c, s in status.items() if s == 'Borrowed'} and
      sum(l['ret'] is None for l in loans) == len(active), 'Borrowed copies <-> active loans (1:1)')
check(all(not (status[c] in ('Damaged', 'Lost') and c in active) for c in status), 'no Damaged/Lost copy on active loan')
check(all(status[c] in ('Damaged', 'Lost') for c in status if c in flagged and status[c] != 'Available' and status[c] != 'Borrowed')
      , 'status values valid')

# ------------------------------------------------------------------ write CSVs
def wcsv(name, header, rows):
    with open(os.path.join(OUT, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(header); w.writerows(rows)
wcsv('authors.csv', ['author_id', 'author_name'], [(author_id[a], a) for a in authors])
wcsv('categories.csv', ['category_id', 'category_name'], [(cat_id[c], n) for c, n in CATS])
wcsv('books.csv', ['book_id', 'title', 'author_id', 'category_id', 'publication_year', 'isbn'],
     [(b['book_id'], b['title'], b['author_id'], b['category_id'], b['year'], b['isbn']) for b in books])
wcsv('book_copies.csv', ['copy_id', 'book_id', 'status'], [(c['copy_id'], c['book'] + 1, status[c['copy_id']]) for c in copies])
wcsv('members.csv', ['member_id', 'name', 'email', 'phone', 'join_date'],
     [(m['id'], m['name'], m['email'], m['phone'], iso(m['join'])) for m in members])
wcsv('loans.csv', ['loan_id', 'copy_id', 'member_id', 'issue_date', 'due_date', 'return_date'],
     [(l['loan_id'], l['copy'], l['member'], iso(l['issue']), iso(l['due']), iso(l['ret'])) for l in loans])
wcsv('fines.csv', ['fine_id', 'loan_id', 'amount', 'paid_status', 'paid_date'],
     [(f['fine_id'], f['loan_id'], f"{f['amount']:.2f}", f['paid_status'], iso(f['paid_date'])) for f in fines])

# ------------------------------------------------------------------ stats for README
Cn = collections.Counter
book_loans = Cn(books[l['book']]['title'] for l in loans)
mem_loans = Cn(l['member'] for l in loans)
tot = len(loans)
st = dict(
    n_auth=len(authors), n_cat=len(CATS), n_books=NB, n_copies=NC, n_mem=NM, n_loans=tot, n_fines=len(fines),
    never=sum(1 for b in books if book_loans[b['title']] == 0),
    top10share=round(100 * sum(sorted(book_loans.values(), reverse=True)[:50]) / tot, 1),
    status=Cn(status.values()),
    active=sum(l['ret'] is None for l in loans),
    overdue_ret=sum(1 for l in loans if l['ret'] and l['ret'] > l['due']),
    late_pct=round(100 * sum(1 for l in loans if l['ret'] and l['ret'] > l['due']) / sum(1 for l in loans if l['ret']), 1),
    avg_dur=round(sum((l['ret'] - l['issue']).days for l in loans if l['ret']) / sum(1 for l in loans if l['ret']), 1),
    paid=sum(f['paid_status'] == 'Paid' for f in fines),
    coll=sum(f['amount'] for f in fines if f['paid_status'] == 'Paid'),
    unp=sum(f['amount'] for f in fines if f['paid_status'] == 'Unpaid'),
)
tiercount = Cn(m['tier'] for m in members)
tierloans = Cn(); [tierloans.update({mem_by_id[k]['tier']: v}) for k, v in mem_loans.items()]
catcount = Cn(b['cat'] for b in books)
catloans = Cn(books[l['book']]['cat'] for l in loans)
monthly = Cn(l['issue'].strftime('%Y-%m') for l in loans)
top = book_loans.most_common(10)
print(st); print(tiercount, tierloans); print(catcount); print(top)
print('zero-loan members', sum(1 for m in members if mem_loans[m['id']] == 0), 'max loans', max(mem_loans.values()))

README = f"""# Library Management & Analytics System - synthetic dataset

Synthetic (but realistic) data for a medium-sized college/public library in India, built for MySQL + SQL analytics.
**Snapshot date ("today") = {ASOF}; loan activity covers {START} to {ASOF}.** Generated by `generate_dataset.py` (seed {SEED}, fully reproducible).

## Record counts
| Table | Rows |
|---|---|
| authors | {st['n_auth']} |
| categories | {st['n_cat']} |
| books | {st['n_books']} |
| book_copies | {st['n_copies']} |
| members | {st['n_mem']} |
| loans | {st['n_loans']} |
| fines | {st['n_fines']} |

## Files
`authors.csv, categories.csv, books.csv, book_copies.csv, members.csv, loans.csv, fines.csv`, `schema.sql` (CREATE TABLEs matching your schema),
`import_data.sql` (LOAD DATA LOCAL INFILE in FK order), `generate_dataset.py` + `catalog.py` (generator and book catalogue).

## How to import
1. `mysql --local-infile=1 -u <user> -p <database>` (server must allow `SET GLOBAL local_infile = 1;`)
2. `SOURCE schema.sql;` then `SOURCE import_data.sql;` (run from the folder containing the CSVs). CSVs are UTF-8, `\\n` line endings; empty fields mean NULL (handled with `NULLIF`).

## Methodology
1. **Catalogue** - 500 real books by real authors (curated list in `catalog.py`), assigned to 23 categories with natural, non-uniform shares (Fiction {round(100*catcount['F']/NB)}%, History {round(100*catcount['H']/NB)}%, Science {round(100*catcount['S']/NB)}%, Philosophy {round(100*catcount['P']/NB)}%, Economics {round(100*catcount['E']/NB)}%, ...). Authors appear only with their own books.
2. **Popularity model** - every book gets a hidden popularity weight = category appeal x author fame x log-normal noise. 27 low-weight books are set to zero demand (never borrowed); the top ~10% of books attract {st['top10share']}% of all loans.
3. **Copies** - copy count follows popularity rank: top 10% of books 5-10 copies, middle 60% 2-5, bottom 30% 1-2 (with ~6% random noise).
4. **Members** - 400 members with regional Indian names (~9% international), synthetic emails/phones, join dates in academic-year waves (Jan and Jul-Aug peaks). Each has an activity tier (very frequent {tiercount['very_frequent']}, frequent {tiercount['frequent']}, occasional {tiercount['occasional']}, rare {tiercount['rare']}), a reader archetype (engineering student, humanities student, casual reader, professional, retired) that drives favourite categories, and a personal lateness propensity (a small group of chronic late returners).
5. **Loans** - a chronological visit simulation: visit dates follow seasonality (exam peaks Mar-Apr / Nov-Dec, summer dip, Sunday + approximate public-holiday closures, growth with membership). A member picks books by popularity x personal taste (higher in exam months for technical/economics titles), often takes 2-3 books per visit (same author / related-book groups -> "borrowed together" patterns), max 5 concurrent loans, can't re-borrow a title already held, and a copy can't be lent while out. Loan periods are mostly 7/14/21 days (some 10/15/28/30).
6. **Returns** - ~40% of in-time returns on the due date, the rest early; ~{st['late_pct']}% of returned loans are late (1-7 days ~60%, 8-30 ~30%, 31-90 ~8%, rare 90+). Lateness is higher for chronic late members, technical categories and May-June.
7. **Fines** - only for returned late loans (1-day lates are often waived as grace). Tiers: 1-5 days Rs.10-50, 6-15 Rs.50-150, 16-30 Rs.150-300, 31-60 Rs.300-600, 60+ Rs.600-1,500 (up to ~2,000), with noise. Paid: {st['paid']} of {st['n_fines']} ({round(100*st['paid']/st['n_fines'],1)}%); recent and chronic-late fines are more likely unpaid. Collected Rs.{st['coll']:,.0f}; outstanding Rs.{st['unp']:,.0f}.

## Key numbers
- Average loan duration (returned loans): {st['avg_dur']} days; late returns {st['overdue_ret']}; active loans {st['active']}
- Copy status: {dict(st['status'])} ({round(100*st['status']['Borrowed']/NC,1)}% of copies currently borrowed)
- Books never borrowed: {st['never']}; most borrowed: {top[0][0]} ({top[0][1]} loans)
- Loans by member tier: {dict(tierloans)}

## Important assumptions
- `return_date IS NULL` <=> the copy's status is `Borrowed` (exactly one active loan). `Damaged`/`Lost` copies were retired after a returned loan (or were never lent); none is on loan.
- Overdue fines are assessed at return; loans still out (even if overdue) have no fine yet.
- Co-authored books are attributed to the first-listed author. Ancient/classical works carry the year of a common modern edition.
- Fine amounts are in INR (Rs.). Joined members only borrow after `join_date`. Nothing is dated after {ASOF}.

## Synthetic-data limitations
- Member names, emails and phone numbers are fabricated; email/phone patterns can coincide with real ones, so do not use them for outreach.
- ISBNs are format-valid (correct ISBN-13 check digit, unique) but **not** the real ISBNs of those titles.
- Loan behaviour comes from a parametric simulation: no real-world noise such as renewals, reservations, lost-book charges, staff holidays or data-entry errors. Seasonality and tier effects are stronger/cleaner than in real data. Public-holiday closures are approximate.
- Book years are first publication dates to the best of the catalogue's knowledge; verify before publishing.
"""
open(os.path.join(OUT, 'README.md'), 'w', encoding='utf-8').write(README)

SCHEMA = """CREATE TABLE authors (author_id INT PRIMARY KEY AUTO_INCREMENT, author_name VARCHAR(100) NOT NULL);
CREATE TABLE categories (category_id INT PRIMARY KEY AUTO_INCREMENT, category_name VARCHAR(50) NOT NULL UNIQUE);
CREATE TABLE books (book_id INT PRIMARY KEY AUTO_INCREMENT, title VARCHAR(200) NOT NULL, author_id INT NOT NULL,
  category_id INT NOT NULL, publication_year SMALLINT, isbn VARCHAR(20) UNIQUE,
  FOREIGN KEY (author_id) REFERENCES authors(author_id), FOREIGN KEY (category_id) REFERENCES categories(category_id));
CREATE TABLE book_copies (copy_id INT PRIMARY KEY AUTO_INCREMENT, book_id INT NOT NULL,
  status ENUM('Available','Borrowed','Damaged','Lost'), FOREIGN KEY (book_id) REFERENCES books(book_id));
CREATE TABLE members (member_id INT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(100) NOT NULL, email VARCHAR(100) UNIQUE,
  phone VARCHAR(15), join_date DATE NOT NULL);
CREATE TABLE loans (loan_id INT PRIMARY KEY AUTO_INCREMENT, copy_id INT NOT NULL, member_id INT NOT NULL,
  issue_date DATE NOT NULL, due_date DATE NOT NULL, return_date DATE NULL,
  FOREIGN KEY (copy_id) REFERENCES book_copies(copy_id), FOREIGN KEY (member_id) REFERENCES members(member_id));
CREATE TABLE fines (fine_id INT PRIMARY KEY AUTO_INCREMENT, loan_id INT NOT NULL UNIQUE, amount DECIMAL(10,2) NOT NULL,
  paid_status ENUM('Paid','Unpaid'), paid_date DATE NULL, FOREIGN KEY (loan_id) REFERENCES loans(loan_id));
"""
open(os.path.join(OUT, 'schema.sql'), 'w').write(SCHEMA)

def load(tbl, cols, setc=''):
    return (f"LOAD DATA LOCAL INFILE '{tbl}.csv'\nINTO TABLE {tbl}\nCHARACTER SET utf8mb4\n"
            f"FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '\"'\nLINES TERMINATED BY '\\n'\nIGNORE 1 LINES\n({cols})"
            f"{setc};\n")
SQL = ("-- Import order respects foreign keys. Run from the folder containing the CSVs.\n"
       "-- Needs: SET GLOBAL local_infile = 1;  and client started with --local-infile=1\n"
       "-- (If the CSVs were saved with Windows CRLF endings, change '\\n' to '\\r\\n'.)\n\n"
       + load('authors', 'author_id, author_name') + '\n' + load('categories', 'category_id, category_name') + '\n'
       + load('books', 'book_id, title, author_id, category_id, publication_year, isbn') + '\n'
       + load('book_copies', 'copy_id, book_id, status') + '\n'
       + load('members', 'member_id, name, email, phone, join_date') + '\n'
       + load('loans', 'loan_id, copy_id, member_id, issue_date, due_date, @return_date', "\nSET return_date = NULLIF(@return_date, '')") + '\n'
       + load('fines', 'fine_id, loan_id, amount, paid_status, @paid_date', "\nSET paid_date = NULLIF(@paid_date, '')")
       + "\n-- Sanity check\nSELECT 'authors' t, COUNT(*) n FROM authors UNION ALL SELECT 'categories', COUNT(*) FROM categories\n"
         "UNION ALL SELECT 'books', COUNT(*) FROM books UNION ALL SELECT 'book_copies', COUNT(*) FROM book_copies\n"
         "UNION ALL SELECT 'members', COUNT(*) FROM members UNION ALL SELECT 'loans', COUNT(*) FROM loans\n"
         "UNION ALL SELECT 'fines', COUNT(*) FROM fines;\n")
open(os.path.join(OUT, 'import_data.sql'), 'w').write(SQL)
print('done')
