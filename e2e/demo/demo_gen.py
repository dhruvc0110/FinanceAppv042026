#!/usr/bin/env python3
"""Generate a realistic synthetic finance.sqlite for demoing FinApp.
Schemas match what the app reads (verified via PRAGMA). The app self-heals any
table/column it adds on load, so we only create + populate what we use.
"""
import sqlite3, random, os, datetime as dt

random.seed(42)
OUT = os.path.join(os.path.dirname(__file__), "finance-demo.sqlite")
if os.path.exists(OUT):
    os.remove(OUT)
con = sqlite3.connect(OUT)
c = con.cursor()
NOW = dt.datetime.utcnow().isoformat() + "Z"

# ---- schema: EVERY table the app expects (exact defs dumped from _initCoreSchema),
#      so no JOIN ever hits a missing table. We only populate a subset below. ----
c.executescript(
    """
    CREATE TABLE Account ( id TEXT PRIMARY KEY, code TEXT NOT NULL UNIQUE, name TEXT NOT NULL, type TEXT NOT NULL, role TEXT, grouping TEXT, hasSubAccounts INTEGER NOT NULL DEFAULT 0, showOnInquiry INTEGER NOT NULL DEFAULT 1, isActive INTEGER NOT NULL DEFAULT 1, createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL, assetClass TEXT, isManualAsset INTEGER DEFAULT 0);
    CREATE TABLE AppSettings ( key TEXT PRIMARY KEY, value TEXT NOT NULL DEFAULT '', updatedAt TEXT NOT NULL);
    CREATE TABLE BankAccount ( id TEXT PRIMARY KEY, name TEXT NOT NULL, type TEXT, assetAccountId TEXT, status TEXT NOT NULL DEFAULT 'Active', createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE BudgetPlan ( id TEXT PRIMARY KEY, accountId TEXT NOT NULL, period TEXT NOT NULL, amount REAL NOT NULL DEFAULT 0, projectedClose REAL);
    CREATE TABLE CreditCard ( id TEXT PRIMARY KEY, name TEXT NOT NULL, liabilityAccountId TEXT, paymentAccountId TEXT, creditLimit REAL, paymentDueDay INTEGER, status TEXT NOT NULL DEFAULT 'ACTIVE', createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE Document ( id TEXT PRIMARY KEY, title TEXT NOT NULL, url TEXT, category TEXT, accountId TEXT, docDate TEXT, notes TEXT, createdAt TEXT, updatedAt TEXT);
    CREATE TABLE DraftBatch ( id TEXT PRIMARY KEY, templateId TEXT, detectedCardName TEXT, status TEXT NOT NULL DEFAULT 'pending', rowCount INTEGER NOT NULL DEFAULT 0, approvedCount INTEGER NOT NULL DEFAULT 0, rejectedCount INTEGER NOT NULL DEFAULT 0, createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE DraftTransaction ( id TEXT PRIMARY KEY, batchId TEXT NOT NULL, date TEXT, description TEXT, amount REAL, txnType TEXT NOT NULL DEFAULT 'charge', suggestedDrAccountId TEXT, suggestedCrAccountId TEXT, drAccountId TEXT, crAccountId TEXT, status TEXT NOT NULL DEFAULT 'pending', rawExtracted TEXT, createdAt TEXT NOT NULL);
    CREATE TABLE DuplicateReview ( id TEXT PRIMARY KEY, txARef TEXT NOT NULL, txBRef TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'FLAGGED', deleteRef TEXT, reviewedAt TEXT, createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE EquityLot ( id TEXT PRIMARY KEY, ticker TEXT NOT NULL, stockName TEXT, trxDate TEXT NOT NULL, period TEXT NOT NULL, qty REAL NOT NULL, price REAL NOT NULL, amount REAL NOT NULL, drAccountId TEXT, crAccountId TEXT, notes TEXT, linkedTxId TEXT, createdAt TEXT NOT NULL);
    CREATE TABLE EquityLotSale ( id TEXT PRIMARY KEY, lotId TEXT NOT NULL, trxDate TEXT NOT NULL, period TEXT NOT NULL, qty REAL NOT NULL, price REAL NOT NULL, proceeds REAL, costBasis REAL, gainLoss REAL, drAccountId TEXT, crAccountId TEXT, notes TEXT, linkedTxId TEXT, createdAt TEXT NOT NULL);
    CREATE TABLE FutureTransaction ( id TEXT PRIMARY KEY, trxDate TEXT NOT NULL, period TEXT NOT NULL, description TEXT, amount REAL NOT NULL, drAccountId TEXT, crAccountId TEXT, drSubId TEXT, crSubId TEXT, notes TEXT, recurrence TEXT, endDate TEXT, isActive INTEGER NOT NULL DEFAULT 1, importSource TEXT, createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE ImportLog ( id TEXT PRIMARY KEY, batchId TEXT NOT NULL, cardName TEXT, templateId TEXT, rowCount INTEGER NOT NULL DEFAULT 0, approvedCount INTEGER NOT NULL DEFAULT 0, rejectedCount INTEGER NOT NULL DEFAULT 0, importedAt TEXT NOT NULL);
    CREATE TABLE MarketPrice ( ticker TEXT PRIMARY KEY, price REAL, updatedAt TEXT, isManual INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE Note ( id TEXT PRIMARY KEY, title TEXT NOT NULL, body TEXT NOT NULL DEFAULT '', createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE NotificationConfig ( id TEXT PRIMARY KEY, creditCardId TEXT NOT NULL, daysInAdvance TEXT NOT NULL DEFAULT '[]', recipientEmail TEXT NOT NULL, isActive INTEGER NOT NULL DEFAULT 1, createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE Period ( period TEXT PRIMARY KEY, isLocked INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE QueryPattern ( id TEXT PRIMARY KEY, signature TEXT NOT NULL, sqlTemplate TEXT NOT NULL, originalQuestion TEXT NOT NULL, hits INTEGER NOT NULL DEFAULT 1, confidence TEXT NOT NULL DEFAULT 'low', lastUsedAt TEXT NOT NULL, createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE RepeatableGenLog ( id TEXT PRIMARY KEY, repeatableId TEXT NOT NULL, period TEXT NOT NULL, createdAt TEXT NOT NULL);
    CREATE TABLE RepeatableTransaction ( id TEXT PRIMARY KEY, name TEXT NOT NULL, description TEXT, amount REAL NOT NULL, dayOfMonth INTEGER, drAccountId TEXT, crAccountId TEXT, notes TEXT, isAutoGenerate TEXT NOT NULL DEFAULT 'N', status TEXT NOT NULL DEFAULT 'Active', createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE RoadmapItem ( id TEXT PRIMARY KEY, theme TEXT, title TEXT, detail TEXT, apps TEXT, enhances INTEGER DEFAULT 0, bucket TEXT DEFAULT '', status TEXT DEFAULT 'Idea', sortOrder INTEGER, notes TEXT DEFAULT '', updatedAt TEXT);
    CREATE TABLE SavedQuery ( id TEXT PRIMARY KEY, name TEXT NOT NULL, question TEXT NOT NULL, mode TEXT NOT NULL DEFAULT 'table', createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE SavedReport ( id TEXT PRIMARY KEY, name TEXT NOT NULL, config TEXT NOT NULL, createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE ScratchPad ( id TEXT PRIMARY KEY, title TEXT NOT NULL, data TEXT NOT NULL DEFAULT '[]', createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE ScreenshotTemplate ( id TEXT PRIMARY KEY, creditCardId TEXT, cardNickname TEXT NOT NULL, dateFormat TEXT, amountConvention TEXT NOT NULL DEFAULT 'negative-charges', excludePending INTEGER NOT NULL DEFAULT 1, paymentKeywords TEXT, refundKeywords TEXT, customNotes TEXT, extractionPrompt TEXT, fingerprintData TEXT, sampleImageDataUrl TEXT, createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE SectionLayout ( id TEXT PRIMARY KEY, section TEXT NOT NULL, config TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE SubAccount ( id TEXT PRIMARY KEY, accountId TEXT NOT NULL, code TEXT NOT NULL, name TEXT NOT NULL, isActive INTEGER NOT NULL DEFAULT 1);
    CREATE TABLE "Transaction" ( id TEXT PRIMARY KEY, trxDate TEXT NOT NULL, period TEXT NOT NULL, description TEXT, amount REAL NOT NULL, drAccountId TEXT, crAccountId TEXT, drSubId TEXT, crSubId TEXT, notes TEXT, isReconciled INTEGER NOT NULL DEFAULT 0, isPending INTEGER NOT NULL DEFAULT 0, importSource TEXT, linkedTxId TEXT, createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL);
    CREATE TABLE TransactionLink ( id TEXT PRIMARY KEY, txAId TEXT NOT NULL, txBId TEXT NOT NULL, note TEXT, createdAt TEXT NOT NULL);
    CREATE TABLE User (id TEXT PRIMARY KEY, preferences TEXT);
    """
)

def A(id, code, name, typ, role=None, assetClass=None, manual=0):
    c.execute("INSERT INTO Account VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
              (id, code, name, typ, role, None, 0, 1, 1, NOW, NOW, assetClass, manual))

# Assets
A('chk','1000','Checking','ASSET',assetClass='Cash')
A('sav','1010','Savings','ASSET',assetClass='Cash')
A('brk','1200','Brokerage','ASSET',assetClass='Equities')
A('ma_house','MA-001','Primary Residence','ASSET',assetClass='Real estate',manual=1)
A('ma_car','MA-002','Tesla Model Y','ASSET',assetClass='Vehicle',manual=1)
A('ma_btc','MA-003','Bitcoin','ASSET',assetClass='Crypto',manual=1)
A('ma_gold','MA-004','Gold & Collectibles','ASSET',assetClass='Precious metals',manual=1)
# Liabilities
A('mort','2000','Mortgage','LIABILITY')
A('ccaaa','2100','AAA Visa','LIABILITY')
A('ccsams','2110','Samsclub','LIABILITY')
# Income
A('inc_sal','4000','Salary','INCOME'); A('inc_sp','4010','Spouse Salary','INCOME')
A('inc_fl','4100','Consulting','INCOME'); A('inc_int','4200','Interest','INCOME'); A('inc_div','4300','Dividends','INCOME')
A('ob','OB','Opening Balance','INCOME','EXCLUDED'); A('ma_eq','MA-EQ','Manual Assets — Offset','INCOME','EXCLUDED')
# Expenses
for eid, code, nm in [('ex_mortint','5000','Mortgage Interest'),('ex_proptax','5010','Property Tax & HOA'),
    ('ex_groc','5100','Groceries'),('ex_dine','5110','Dining Out'),('ex_trans','5200','Transportation'),
    ('ex_auto','5210','Auto & Insurance'),('ex_util','5300','Utilities'),('ex_health','5400','Healthcare'),
    ('ex_ent','5500','Entertainment'),('ex_travel','5600','Travel'),('ex_shop','5700','Shopping'),
    ('ex_subs','5800','Subscriptions'),('ex_child','5900','Childcare & Education'),('ex_misc','5950','Miscellaneous')]:
    A(eid, code, nm, 'EXPENSE')

c.execute("INSERT INTO BankAccount VALUES (?,?,?,?,?,?,?)", ('ba_chk','Chase Checking','Checking','chk','Active',NOW,NOW))
c.execute("INSERT INTO BankAccount VALUES (?,?,?,?,?,?,?)", ('ba_sav','Ally Savings','Savings','sav','Active',NOW,NOW))
c.execute("INSERT INTO CreditCard VALUES (?,?,?,?,?,?,?,?,?)", ('cc_aaa','AAA Visa','ccaaa','chk',15000,12,'ACTIVE',NOW,NOW))
c.execute("INSERT INTO CreditCard VALUES (?,?,?,?,?,?,?,?,?)", ('cc_sams','Samsclub','ccsams','chk',8000,5,'ACTIVE',NOW,NOW))
c.execute("INSERT INTO NotificationConfig VALUES (?,?,?,?,?,?,?)", ('n1','cc_aaa','[2,5,7]','demo@example.com',1,NOW,NOW))
c.execute("INSERT INTO NotificationConfig VALUES (?,?,?,?,?,?,?)", ('n2','cc_sams','[2,5,7]','demo@example.com',1,NOW,NOW))
c.execute("INSERT INTO User VALUES (?,?)", ('u1','{"dashboardTiles":{},"dashboardTileOrder":[]}'))

# ---- periods (24 months: 2024-07 .. 2026-06) ----
months = []
y, m = 2024, 7
for _ in range(24):
    p = f"{y}{m:02d}"
    months.append({'p': p, 'y': y, 'm': m, 'ym': f"{y}-{m:02d}"})
    c.execute("INSERT INTO Period VALUES (?,0)", (p,))
    m += 1
    if m > 12:
        m = 1; y += 1

_c = [0]
def T(dr, cr, amt, desc, date, period, src='Manual'):
    amt = round(amt, 2)
    if amt <= 0:
        return 0
    c.execute('INSERT INTO "Transaction" VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
              (f"t{_c[0]}", date, period, desc, amt, dr, cr, None, None, None, 0, 0, src, None, NOW, NOW))
    _c[0] += 1
    return amt

def RND(b, s):
    return round(b + random.uniform(-s, s))

# Opening balances (EXCLUDED offsets keep these out of P&L while net worth reflects them)
T('chk','ob',12000,'Opening balance','2024-07-01','202407')
T('sav','ob',38000,'Opening balance','2024-07-01','202407')
T('ob','mort',510000,'Opening mortgage balance','2024-07-01','202407')
T('ma_house','ma_eq',680000,'Opening value','2024-07-01','202407','Manual Asset')
T('ma_car','ma_eq',48000,'Opening value','2024-07-01','202407','Manual Asset')
T('ma_btc','ma_eq',22000,'Opening value','2024-07-01','202407','Manual Asset')
T('ma_gold','ma_eq',12000,'Opening value','2024-07-01','202407','Manual Asset')

aaa_prev = sams_prev = 0
for idx, mo in enumerate(months):
    d = lambda day: f"{mo['ym']}-{day:02d}"
    T('chk','inc_sal',RND(9500,150),'Salary',d(1),mo['p'])
    T('chk','inc_sp',RND(6800,120),'Spouse salary',d(1),mo['p'])
    if idx % 3 == 2:
        T('chk','inc_fl',RND(1500,400),'Consulting income',d(18),mo['p'])
    T('sav','inc_int',RND(120,30),'Savings interest',d(28),mo['p'])
    if mo['m'] % 3 == 0:
        T('chk','inc_div',RND(320,60),'Dividends',d(15),mo['p'])
    T('ex_groc','chk',RND(820,90),'Groceries',d(7),mo['p'])
    T('ex_groc','chk',RND(310,60),'Groceries',d(21),mo['p'])
    T('ex_util','chk',RND(300,40),'Utilities',d(12),mo['p'])
    T('ex_auto','chk',215,'Auto insurance',d(3),mo['p'])
    T('ex_health','chk',RND(160,90),'Healthcare',d(9),mo['p'])
    T('ex_child','chk',1100,'Childcare',d(2),mo['p'])
    T('ex_misc','chk',RND(120,60),'Miscellaneous',d(24),mo['p'])
    if mo['m'] % 3 == 0:
        T('ex_proptax','chk',1800,'Property tax & HOA',d(15),mo['p'])
    aaa = 0
    aaa += T('ex_dine','ccaaa',RND(410,120),'Dining out',d(6),mo['p'])
    aaa += T('ex_trans','ccaaa',RND(270,60),'Transportation',d(11),mo['p'])
    aaa += T('ex_ent','ccaaa',RND(200,90),'Entertainment',d(16),mo['p'])
    aaa += T('ex_subs','ccaaa',95,'Subscriptions',d(1),mo['p'])
    if idx % 4 == 1:
        aaa += T('ex_travel','ccaaa',RND(1400,400),'Travel',d(19),mo['p'])
    sams = 0
    sams += T('ex_shop','ccsams',RND(360,150),'Shopping',d(13),mo['p'])
    sams += T('ex_groc','ccsams',RND(180,70),'Warehouse run',d(26),mo['p'])
    if aaa_prev > 0:
        T('ccaaa','chk',aaa_prev,'AAA Visa payment',d(10),mo['p'])
    if sams_prev > 0:
        T('ccsams','chk',sams_prev,'Samsclub payment',d(4),mo['p'])
    aaa_prev, sams_prev = aaa, sams
    T('ex_mortint','chk',RND(1850,30)-idx*4,'Mortgage interest',d(1),mo['p'])
    T('mort','chk',700+idx*5,'Mortgage principal',d(1),mo['p'])

def RV(acct, amt, desc, date, period):
    if amt >= 0:
        T(acct,'ma_eq',amt,desc,date,period,'Manual Asset')
    else:
        T('ma_eq',acct,-amt,desc,date,period,'Manual Asset')

RV('ma_house',12000,'Revaluation +','2025-01-15','202501'); RV('ma_house',14000,'Revaluation +','2025-07-15','202507'); RV('ma_house',9000,'Revaluation +','2026-01-15','202601')
RV('ma_car',-4000,'Revaluation -','2024-12-15','202412'); RV('ma_car',-3500,'Revaluation -','2025-06-15','202506')
RV('ma_btc',6000,'Revaluation +','2024-11-15','202411'); RV('ma_btc',9000,'Revaluation +','2025-03-15','202503'); RV('ma_btc',-5000,'Revaluation -','2025-09-15','202509'); RV('ma_btc',8000,'Revaluation +','2026-02-15','202602')
RV('ma_gold',2000,'Revaluation +','2025-04-15','202504'); RV('ma_gold',1500,'Revaluation +','2025-12-15','202512')

# Equity lots + ledger buys
def LOT(lid, tk, nm, date, period, qty, price):
    amt = round(qty * price, 2)
    c.execute("INSERT INTO EquityLot VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
              (lid, tk, nm, date, period, qty, price, amt, 'brk', 'chk', None, 'l_'+lid, NOW))
    T('brk','chk',amt,f'Buy {qty} {tk}',date,period,'Equity')

LOT('L1','VTI','Vanguard Total Market','2024-08-12','202408',80,245)
LOT('L2','VTI','Vanguard Total Market','2025-03-10','202503',40,262)
LOT('L3','AAPL','Apple Inc','2024-09-09','202409',50,188)
LOT('L4','MSFT','Microsoft Corp','2024-10-14','202410',25,405)
LOT('L5','NVDA','NVIDIA Corp','2025-01-21','202501',30,102)
for tk, pr in [('VTI',295),('AAPL',232),('MSFT',470),('NVDA',142)]:
    c.execute("INSERT INTO MarketPrice VALUES (?,?,?,1)", (tk, pr, NOW))

# Budget plans per expense category per period
budgets = {'ex_groc':1150,'ex_dine':450,'ex_trans':300,'ex_auto':215,'ex_util':320,'ex_health':200,
           'ex_ent':220,'ex_travel':400,'ex_shop':400,'ex_subs':95,'ex_child':1100,'ex_misc':150,
           'ex_mortint':1850,'ex_proptax':600}
_b = 0
for mo in months:
    for acct, amt in budgets.items():
        c.execute("INSERT INTO BudgetPlan VALUES (?,?,?,?,?)", (f"bp{_b}", acct, mo['p'], amt, None)); _b += 1

# Documents
for did, title, url, cat, acct, date in [
    ('d1','Mortgage statement 2026','https://drive.google.com/demo/mortgage','Statement','ma_house','2026-01-05'),
    ('d2','Homeowners insurance policy','https://drive.google.com/demo/home-ins','Insurance','ma_house','2025-11-01'),
    ('d3','Auto insurance policy','https://drive.google.com/demo/auto-ins','Insurance','ma_car','2026-02-01'),
    ('d4','2025 tax return','https://drive.google.com/demo/tax2025','Tax',None,'2026-04-10'),
    ('d5','Property deed','','Deed','ma_house','2019-06-01'),
    ('d6','Brokerage statement Q1','https://drive.google.com/demo/brk-q1','Statement','brk','2026-03-31')]:
    c.execute("INSERT INTO Document VALUES (?,?,?,?,?,?,?,?,?)", (did,title,url,cat,acct,date,None,NOW,NOW))

# Upcoming bills (FutureTransaction)
for fid, date, period, desc, amt, dr, cr in [
    ('f1','2026-07-01','202607','Mortgage payment',2570,'ex_mortint','chk'),
    ('f2','2026-07-15','202607','Property tax & HOA',1800,'ex_proptax','chk'),
    ('f3','2026-07-03','202607','Auto insurance',215,'ex_auto','chk')]:
    c.execute("INSERT INTO FutureTransaction VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
              (fid,date,period,desc,amt,dr,cr,None,None,None,'Monthly',None,1,'Scheduled',NOW,NOW))

con.commit()
tx = c.execute('SELECT COUNT(*) FROM "Transaction"').fetchone()[0]
con.close()
print(f"Wrote {OUT}  ({os.path.getsize(OUT)} bytes, {tx} transactions)")
