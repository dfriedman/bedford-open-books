import hashlib, json, zipfile
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
HARNESS = BASE / 'harness'

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()

docs_spec = {
    'fs_2025': ('docs/Audited_Financial_Statements/5070_Final_2025_TOB_Audited_Financial_Statements.pdf', 'extracted/fs_2025.txt', 'https://bedfordny.gov/DocumentCenter/View/5070/Final-2025-TOB-Audited-Financial-Statements'),
    'fs_2024': ('docs/Audited_Financial_Statements/3952_Final_2024_TOB_Audited_Financial_Statements.pdf', 'extracted/fs_2024.txt', 'https://bedfordny.gov/DocumentCenter/View/3952/Final-2024-TOB-Audited-Financial-Statements'),
    'fs_2023': ('docs/Audited_Financial_Statements/1943_Final_2023_Town_of_Bedford_FS.pdf', 'extracted/fs_2023.txt', 'https://bedfordny.gov/DocumentCenter/View/1943/Final-2023-Town-of-Bedford-FS'),
    'fs_2022': ('docs/Audited_Financial_Statements/1942_2022_Town_of_Bedford_Audited_Financial_Statements.pdf', 'extracted/fs_2022.txt', 'https://bedfordny.gov/DocumentCenter/View/1942/2022-Town-of-Bedford---Audited-Financial-Statements-'),
    'fs_2021': ('docs/Audited_Financial_Statements/1941_2021_Town_of_Bedford_FS_Final.pdf', 'extracted/fs_2021.txt', 'https://bedfordny.gov/DocumentCenter/View/1941/2021-Town-of-Bedford-FS---Final'),
    'budget_2020_adopted': ('docs/Budgets/1141_2020_Adopted_Town_Budget_Final.pdf', None, 'https://bedfordny.gov/DocumentCenter/View/1141/2020-Adopted-Town-Budget---Final'),
    'budget_2021_adopted': ('docs/Budgets/1140_2021_Adopted_Town_Budget_Final.pdf', None, 'https://bedfordny.gov/DocumentCenter/View/1140/2021-Adopted-Town-Budget---Final'),
    'budget_2022_adopted': ('docs/Budgets/1142_2022_Adopted_Town_Budget_Final.pdf', None, 'https://bedfordny.gov/DocumentCenter/View/1142/2022-Adopted-Town-Budget---Final'),
    'budget_2023_adopted': ('docs/Budgets/153_2023_Adopted_Town_Budget.pdf', None, 'https://bedfordny.gov/DocumentCenter/View/153/2023-Adopted-Town-Budget-PDF'),
    'budget_2024_adopted': ('docs/Budgets/1456_2024_Adopted_Budget.pdf', None, 'https://bedfordny.gov/DocumentCenter/View/1456/2024-Adopted-Budget-PDF'),
    'budget_2025_adopted': ('docs/Budgets/3120_2025_Adopted_Budget.pdf', 'extracted/budget_2025_adopted_top.txt', 'https://bedfordny.gov/DocumentCenter/View/3120/2025-Adopted-Budget-PDF'),
    'budget_2026_adopted': ('docs/Budgets/4478_2026_Adopted_Budget.pdf', 'extracted/budget_2026_adopted_top.txt', 'https://bedfordny.gov/DocumentCenter/View/4478/2026-Adopted-Budget-PDF'),
    'budget_2027_tentative': ('docs/Budgets/5403_2027_TENTATIVE_BUDGET.pdf', 'extracted/budget_2027_tentative_top.txt', 'https://bedfordny.gov/DocumentCenter/View/5403/2027-TENTATIVE-BUDGET'),
    'ppt_2027': ('docs/Budgets/5445_2027_BUDGET_POWER_POINT_002.pptx', 'extracted/ppt_2027.txt', 'https://bedfordny.gov/DocumentCenter/View/5445/2027-BUDGET-POWER-POINT-002'),
    'sp_2023': ('docs/SP_Rating/1149_Standard_and_Poors_Triple_AAA_Rating_Bedford_2023.pdf', 'extracted/sp_2023.txt', 'https://bedfordny.gov/DocumentCenter/View/1149/Standard-and-Poors-Triple-AAA-Rating---Bedford-2023-PDF'),
    'proj_summary': ('docs/Financial_Projections/158_Major_Fund_Summary_2024_to_2028.pdf', 'extracted/proj_summary_2024_2028.txt', 'https://bedfordny.gov/DocumentCenter/View/158/Major-Fund-Summary-2024-to-2028-PDF'),
    'sust_2025': ('docs/Sustainability_Reports_and_Plans/4477_2025_Annual_Report_Sustainability_and_Climate_Action.pptx', 'extracted/sustainability_2025.txt', 'https://bedfordny.gov/DocumentCenter/View/4477/2025-Annual-Report---Sustainability-and-Climate-Action'),
}

documents = {}
for doc_id, (raw_p, ext_p, url) in docs_spec.items():
    documents[doc_id] = {
        'raw_path': raw_p,
        'extracted_path': ext_p,
        'url': url,
        'sha256': sha256_file(BASE / raw_p)
    }

# Inspect media in ppt_2027 for visual slide image provenance
with zipfile.ZipFile(BASE / docs_spec['ppt_2027'][0]) as z:
    rels = {}
    for s in [9, 11, 12, 15, 17]:
        rp = f'ppt/slides/_rels/slide{s}.xml.rels'
        if rp in z.namelist():
            import re
            txt = z.read(rp).decode('utf-8', errors='replace')
            imgs = re.findall(r'Target="\.\./media/([^"]+)"', txt)
            rels[s] = ['ppt/media/' + im for im in imgs]
    print('PPTX 2027 slide media:', rels)

claims = [
    # --- S&P AAA RATING & ECONOMY ---
    {'claim_id': 'SP23_RATING_AAA', 'doc_id': 'sp_2023', 'page': 2, 'value': None, 'description': 'S&P AAA/Stable GO rating affirmed Aug 24, 2023', 'verbatim_quote': "LongTermRating AAA/Stable Affirmed"},
    {'claim_id': 'SP23_POPULATION', 'doc_id': 'sp_2023', 'page': 3, 'value': 18468, 'description': 'Population 18,468 (2022)', 'verbatim_quote': 'Population 18,468 17,640 17,615'},
    {'claim_id': 'SP23_MARKET_VALUE', 'doc_id': 'sp_2023', 'page': 3, 'value': 6427173, 'description': 'Full market value $6,427,173 ($000s)', 'verbatim_quote': 'Marketvalue($000) 6,427,173 5,237,146 5,461,316 5,331,357'},
    {'claim_id': 'SP23_MV_PER_CAP', 'doc_id': 'sp_2023', 'page': 3, 'value': 348017, 'description': 'Market value per capita $348,017', 'verbatim_quote': 'Marketvaluepercapita($) 348,017'},
    {'claim_id': 'SP23_EBI_PCT', 'doc_id': 'sp_2023', 'page': 3, 'value': 203.4, 'description': 'Projected per capita EBI 203.4% of U.S.', 'verbatim_quote': 'Projectedpercapitaeffectivebuyingincome(EBI)(%)ofU.S. 203.4'},
    {'claim_id': 'SP23_OPEB_STATUTE', 'doc_id': 'sp_2023', 'page': 3, 'value': None, 'description': 'NY statutory framework limits creation of OPEB trust funds', 'verbatim_quote': 'limitingthecreationoftrustfundstooffsetOPEBliabilitiesasa governanceweakness'},

    # --- FY2025 AUDITED FINANCIAL STATEMENTS ---
    {'claim_id': 'FS25_FB_POLICY_15PCT', 'doc_id': 'fs_2025', 'page': 7, 'value': 15, 'description': '2016 Fund Balance Policy 15% minimum in General and Highway Funds', 'verbatim_quote': 'Fund Balance Policy initially adopted in 2016 ensuresthat reserves in the General and Highway Funds are always maintained at levels of not less than 15%'},
    {'claim_id': 'FS25_TOT_NET_POS', 'doc_id': 'fs_2025', 'page': 10, 'value': 35677617, 'description': 'FY2025 Government-Wide Total Net Position $35,677,617', 'verbatim_quote': 'Total Net Position $ 35,677,617 $ 26,321,401'},
    {'claim_id': 'FS25_UNREST_NET_POS', 'doc_id': 'fs_2025', 'page': 10, 'value': -56390504, 'description': 'FY2025 Unrestricted Net Position deficit ($56,390,504)', 'verbatim_quote': 'Unrestricted (56,390,504) (60,635,108)'},
    {'claim_id': 'FS25_GW_TOTAL_REV', 'doc_id': 'fs_2025', 'page': 12, 'value': 51415535, 'description': 'FY2025 GW Total Revenues $51,415,535', 'verbatim_quote': 'Total Revenues 51,415,535 61,694,623'},
    {'claim_id': 'FS25_GW_TOTAL_EXP', 'doc_id': 'fs_2025', 'page': 12, 'value': 42059319, 'description': 'FY2025 GW Total Expenses $42,059,319', 'verbatim_quote': 'Total Expenses 42,059,319 42,103,392'},
    {'claim_id': 'FS25_GF_UNASSIGNED', 'doc_id': 'fs_2025', 'page': 20, 'value': 15537071, 'description': 'FY2025 General Fund Unassigned FB $15,537,071', 'verbatim_quote': 'Unassigned 15,537,071 - -'},
    {'claim_id': 'FS25_GF_TOTAL_FB', 'doc_id': 'fs_2025', 'page': 20, 'value': 18500517, 'description': 'FY2025 General Fund Total FB $18,500,517', 'verbatim_quote': 'Total Fund Balances 18,500,517 8,125,757 5,246,136'},
    {'claim_id': 'FS25_HW_TOTAL_FB', 'doc_id': 'fs_2025', 'page': 20, 'value': 8125757, 'description': 'FY2025 Highway Fund Total FB $8,125,757', 'verbatim_quote': 'Total Fund Balances 18,500,517 8,125,757 5,246,136'},
    {'claim_id': 'FS25_SD_TOTAL_FB', 'doc_id': 'fs_2025', 'page': 20, 'value': 5246136, 'description': 'FY2025 Special Districts Total FB $5,246,136', 'verbatim_quote': 'Total Fund Balances 18,500,517 8,125,757 5,246,136'},
    {'claim_id': 'FS25_TOT_GOV_FB', 'doc_id': 'fs_2025', 'page': 21, 'value': 39502695, 'description': 'FY2025 Total Governmental Fund Balances $39,502,695', 'verbatim_quote': '6,235,925 1,078,971 315,389 39,502,695'},
    {'claim_id': 'FS25_TOT_GOV_CASH', 'doc_id': 'fs_2025', 'page': 21, 'value': 40702674, 'description': 'FY2025 Total Governmental Cash & Equivalents $40,702,674', 'verbatim_quote': '$ 6,924,349 $ 648,454 $ 296,185 $ 40,702,674'},
    {'claim_id': 'FS25_TOT_GOV_INV', 'doc_id': 'fs_2025', 'page': 21, 'value': 1016731, 'description': 'FY2025 Total Governmental Investments $1,016,731', 'verbatim_quote': '- - - 1,016,731'},
    {'claim_id': 'FS25_GF_REV', 'doc_id': 'fs_2025', 'page': 23, 'value': 30691552, 'description': 'FY2025 General Fund Total Revenues $30,691,552', 'verbatim_quote': 'Total Revenues 30,691,552 9,816,921 9,196,574'},
    {'claim_id': 'FS25_GF_EXP', 'doc_id': 'fs_2025', 'page': 23, 'value': 26228848, 'description': 'FY2025 General Fund Total Expenditures $26,228,848', 'verbatim_quote': 'Total Expenditures 26,228,848 7,837,356 7,582,558'},
    {'claim_id': 'FS25_GF_CHG_FB', 'doc_id': 'fs_2025', 'page': 23, 'value': 1222361, 'description': 'FY2025 General Fund Net Change in FB +$1,222,361', 'verbatim_quote': 'Net Change in Fund Balances 1,222,361 489,259 (251,662)'},
    {'claim_id': 'FS25_TOT_GOV_EXP', 'doc_id': 'fs_2025', 'page': 24, 'value': 53979401, 'description': 'FY2025 Total Governmental Expenditures $53,979,401', 'verbatim_quote': '7,228,103 4,961,508 141,028 53,979,401'},
    {'claim_id': 'FS25_CAP_OUTLAY', 'doc_id': 'fs_2025', 'page': 24, 'value': 7228103, 'description': 'FY2025 Capital Projects Outlay $7,228,103', 'verbatim_quote': '7,228,103 - - 7,228,103'},
    {'claim_id': 'FS25_GO_BONDS', 'doc_id': 'fs_2025', 'page': 44, 'value': 43015296, 'description': 'FY2025 GO Bonds Payable $43,015,296', 'verbatim_quote': 'General Obligation Bonds Payable $ 41,249,997 $ 5,735,300 $ 3,970,001 $ 43,015,296 $ 4,275,297'},
    {'claim_id': 'FS25_BOND_PREMIUM', 'doc_id': 'fs_2025', 'page': 44, 'value': 1325577, 'description': 'FY2025 Unamortized Bond Premium $1,325,577', 'verbatim_quote': 'on bonds 964,488 430,517 69,428 1,325,577 -'},
    {'claim_id': 'FS25_BAN_2025', 'doc_id': 'fs_2025', 'page': 44, 'value': 1252000, 'description': 'FY2025 Land Purchase BAN $1,252,000', 'verbatim_quote': 'Land Purchase 2024 1/10/2025 3.69 % $ 1,565,000 $ - $ 313,000 $ 1,252,000'},
    {'claim_id': 'FS25_COMP_ABS', 'doc_id': 'fs_2025', 'page': 44, 'value': 2050988, 'description': 'FY2025 Compensated Absences $2,050,988', 'verbatim_quote': 'Compensated Absences 2,068,528 - 17,540 ** 2,050,988 205,000'},
    {'claim_id': 'FS25_NPL_ERS', 'doc_id': 'fs_2025', 'page': 44, 'value': 3797686, 'description': 'FY2025 Net Pension Liability ERS $3,797,686', 'verbatim_quote': 'Net Pension Liability - ERS 3,492,712 304,974 - 3,797,686 -'},
    {'claim_id': 'FS25_NPL_PFRS', 'doc_id': 'fs_2025', 'page': 44, 'value': 7164225, 'description': 'FY2025 Net Pension Liability PFRS $7,164,225', 'verbatim_quote': 'Net Pension Liability - PFRS 6,317,335 846,890 - 7,164,225 -'},
    {'claim_id': 'FS25_OPEB_LIAB', 'doc_id': 'fs_2025', 'page': 44, 'value': 80947556, 'description': 'FY2025 Total OPEB Liability $80,947,556', 'verbatim_quote': 'Liability 78,010,799 7,388,513 4,451,756 80,947,556 3,000,000'},
    {'claim_id': 'FS25_DEBT_2026', 'doc_id': 'fs_2025', 'page': 45, 'value': 5389691, 'description': 'GO Bond Debt Service 2026 $5,389,691', 'verbatim_quote': '2026 $ 4,275,297 $ 1,114,394 $ 5,389,691'},
    {'claim_id': 'FS25_DEBT_TOT_INT', 'doc_id': 'fs_2025', 'page': 45, 'value': 8209513, 'description': 'GO Bond Total Interest to Maturity $8,209,513', 'verbatim_quote': '$ 43,015,296 $ 8,209,513 $ 51,224,809'},
    {'claim_id': 'FS25_PEN_ERS_PAID', 'doc_id': 'fs_2025', 'page': 48, 'value': 1524500, 'description': 'FY2025 ERS pension contributions $1,524,500', 'verbatim_quote': 'Total $ 1,524,500 $ 1,809,581'},
    {'claim_id': 'FS25_PEN_PFRS_PAID', 'doc_id': 'fs_2025', 'page': 48, 'value': 1809581, 'description': 'FY2025 PFRS pension contributions $1,809,581', 'verbatim_quote': 'Total $ 1,524,500 $ 1,809,581'},
    {'claim_id': 'FS25_PEN_SENS_ERS_DOWN', 'doc_id': 'fs_2025', 'page': 50, 'value': 10990981, 'description': 'ERS NPL at -1% discount rate (4.9%): $10,990,981', 'verbatim_quote': 'ERS net pension liability (asset) $ 10,990,981 $ 3,797,686 $ (2,208,720)'},
    {'claim_id': 'FS25_PEN_SENS_PFRS_DOWN', 'doc_id': 'fs_2025', 'page': 50, 'value': 15106072, 'description': 'PFRS NPL at -1% discount rate (4.9%): $15,106,072', 'verbatim_quote': 'PFRS net pension liability (asset) $ 15,106,072 $ 7,164,225 $ 609,373'},
    {'claim_id': 'FS25_PEN_FUNDED_ERS', 'doc_id': 'fs_2025', 'page': 50, 'value': 93.08, 'description': 'ERS funded ratio 93.08%', 'verbatim_quote': 'percentage of total pension liability 93.08% 87.53% 92.16%'},
    {'claim_id': 'FS25_PEN_FUNDED_PFRS', 'doc_id': 'fs_2025', 'page': 50, 'value': 87.53, 'description': 'PFRS funded ratio 87.53%', 'verbatim_quote': 'percentage of total pension liability 93.08% 87.53% 92.16%'},
    {'claim_id': 'FS25_OPEB_RETIREES', 'doc_id': 'fs_2025', 'page': 51, 'value': 147, 'description': '147 inactive employees receiving OPEB benefits', 'verbatim_quote': 'Inactive employees currently receiving benefit payments 147'},
    {'claim_id': 'FS25_OPEB_ACTIVES', 'doc_id': 'fs_2025', 'page': 51, 'value': 116, 'description': '116 active employees covered by OPEB', 'verbatim_quote': 'Active employees 116'},
    {'claim_id': 'FS25_OPEB_DR_DOWN', 'doc_id': 'fs_2025', 'page': 52, 'value': 92903152, 'description': 'OPEB liability at -1% discount rate (3.43%): $92,903,152', 'verbatim_quote': 'Total OPEB Liability $ 92,903,152 $ 80,947,556 $ 71,279,608'},
    {'claim_id': 'FS25_OPEB_HC_UP', 'doc_id': 'fs_2025', 'page': 52, 'value': 93466088, 'description': 'OPEB liability at +1% healthcare trend: $93,466,088', 'verbatim_quote': 'Total OPEB Liability $ 70,920,367 $ 80,947,556 $ 93,466,088'},
    {'claim_id': 'FS25_OPEB_PAYGO', 'doc_id': 'fs_2025', 'page': 58, 'value': 2970399, 'description': 'FY2025 OPEB pay-go benefit payments $2,970,399', 'verbatim_quote': 'Benefit payments (2,970,399) (2,940,682) (2,480,250)'},
    {'claim_id': 'FS25_SALES_TAX', 'doc_id': 'fs_2025', 'page': 67, 'value': 4851581, 'description': 'FY2025 County sales tax distribution $4,851,581', 'verbatim_quote': 'from County 4,600,000 4,600,000 4,851,581 251,581 4,644,328'},
    {'claim_id': 'FS25_SAFETY_INSP', 'doc_id': 'fs_2025', 'page': 67, 'value': 1381875, 'description': 'FY2025 Safety inspection fees $1,381,875', 'verbatim_quote': 'Safety inspection fees 1,000,000 1,000,000 1,381,875 381,875 1,378,563'},
    {'claim_id': 'FS25_MORTGAGE_TAX', 'doc_id': 'fs_2025', 'page': 68, 'value': 1125012, 'description': 'FY2025 Mortgage recording tax $1,125,012', 'verbatim_quote': 'Mortgage tax 990,000 990,000 1,125,012 135,012 665,276'},
    {'claim_id': 'FS25_ARPA_PASS', 'doc_id': 'fs_2025', 'page': 68, 'value': 1176800, 'description': 'FY2025 ARPA federal aid $1,176,800', 'verbatim_quote': 'American rescue plan - 1,170,398 1,176,800 6,402 116,535'},
    {'claim_id': 'FS25_SD_CONSOL_WATER_FB', 'doc_id': 'fs_2025', 'page': 75, 'value': 2664734, 'description': 'Consolidated Water FY2025 ending FB $2,664,734', 'verbatim_quote': 'Total Fund Balances (Deficits) 2,664,734 214,208 141,962 232,878 309,515 311,200 1,107,690'},
    {'claim_id': 'FS25_SD_BV_LIGHT_DEFICIT', 'doc_id': 'fs_2025', 'page': 76, 'value': -6463, 'description': 'Bedford Village Lighting FY2025 deficit ($6,463)', 'verbatim_quote': '(6,463) 49,386 26,209 51,008 40,824 54,091 48,894 5,246,136 5,497,798'},
    {'claim_id': 'FS25_SD_BHK_SEWER_FB', 'doc_id': 'fs_2025', 'page': 76, 'value': 54091, 'description': 'BHK Business Sewer FY2025 ending FB $54,091', 'verbatim_quote': '(6,463) 49,386 26,209 51,008 40,824 54,091 48,894 5,246,136 5,497,798'},

    # --- PRIOR AUDITED YEARS (2021-2024 ANCHORS) ---
    {'claim_id': 'FS21_TOT_GOV_FB', 'doc_id': 'fs_2021', 'page': 25, 'value': 30721709, 'description': 'FY2021 Total Gov Fund Balances $30,721,709', 'verbatim_quote': '7,392,119 642,851 240,165 30,721,709'},
    {'claim_id': 'FS21_GF_UNASSIGNED', 'doc_id': 'fs_2021', 'page': 24, 'value': 9937398, 'description': 'FY2021 General Fund Unassigned FB $9,937,398', 'verbatim_quote': 'Unassigned 9,937,398 - -'},
    {'claim_id': 'FS22_TOT_GOV_FB', 'doc_id': 'fs_2022', 'page': 25, 'value': 32667582, 'description': 'FY2022 Total Gov Fund Balances $32,667,582', 'verbatim_quote': '4,244,002 283,522 241,935 32,667,582'},
    {'claim_id': 'FS23_TOT_GOV_FB', 'doc_id': 'fs_2023', 'page': 25, 'value': 38061278, 'description': 'FY2023 Total Gov Fund Balances $38,061,278', 'verbatim_quote': '6,339,423 363,520 255,792 38,061,278'},
    {'claim_id': 'FS24_TOT_GOV_FB', 'doc_id': 'fs_2024', 'page': 23, 'value': 35797935, 'description': 'FY2024 Total Gov Fund Balances $35,797,935', 'verbatim_quote': '4,651,499 462,708 271,276 35,797,935'},

    # --- 2025, 2026 ADOPTED & 2027 TENTATIVE BUDGETS ---
    {'claim_id': 'BUD25_LEVY_AND_CAP', 'doc_id': 'budget_2025_adopted', 'page': 3, 'value': 30189657, 'description': '2025 Adopted All-Funds Levy $30,189,657', 'verbatim_quote': '29,375,569 30,189,657 2.77% 814,088'},
    {'claim_id': 'BUD26_LIB_CARVEOUT', 'doc_id': 'budget_2026_adopted', 'page': 4, 'value': -1754772, 'description': '2026 Library removal from General Fund -$1,754,772', 'verbatim_quote': '1 General Fund 16,726,261 17,166,318 2.63% 440,057 -1,754,772 15,411,546 -7.86% -1,314,715'},
    {'claim_id': 'BUD26_LEVY_WITH_LIB', 'doc_id': 'budget_2026_adopted', 'page': 4, 'value': 30939035, 'description': '2026 All-Funds Levy before Library removal $30,939,035 (+2.48%)', 'verbatim_quote': '30,189,657 30,939,035 2.48% 749,378 29,184,263 -3.33% -1,005,394'},
    {'claim_id': 'BUD26_ALL_APPROP', 'doc_id': 'budget_2026_adopted', 'page': 5, 'value': 47598369, 'description': '2026 Adopted All-Funds Appropriations $47,598,369', 'verbatim_quote': '30,189,657 29,184,263 -3.33% ( 1,005,394) 47,598,369 18,414,106'},
    {'claim_id': 'BUD27_ALL_APPROP', 'doc_id': 'budget_2027_tentative', 'page': 4, 'value': 49227533, 'description': '2027 Tentative All-Funds Appropriations $49,227,533', 'verbatim_quote': '745,492 49,227,533 19,297,778'},
    {'claim_id': 'BUD27_ALL_LEVY', 'doc_id': 'budget_2027_tentative', 'page': 3, 'value': 29929755, 'description': '2027 Tentative All-Funds Tax Levy $29,929,755 (+2.55%)', 'verbatim_quote': '29,184,245 29,929,755 2.55% 745,510'},
    {'claim_id': 'BUD27_CAP_LIMIT', 'doc_id': 'budget_2027_tentative', 'page': 3, 'value': 30505517, 'description': '2027 NYS Tax Cap Limit $30,505,517', 'verbatim_quote': 'Tax Cap Levy Limits 2027 30,505,517'},
    {'claim_id': 'BUD27_CAP_HEADROOM', 'doc_id': 'budget_2027_tentative', 'page': 3, 'value': 575762, 'description': '2027 Tax Cap Excess/Headroom $575,762', 'verbatim_quote': 'Excess/Reserve $ 5 75,762'},
    {'claim_id': 'BUD27_TW_RATE', 'doc_id': 'budget_2027_tentative', 'page': 5, 'value': 41.6473, 'description': '2027 Tentative Town-Wide Tax Rate $41.6473/$1,000 AV', 'verbatim_quote': '42.7582 40.6876 41.6473'},

    # --- SUSTAINABILITY 2025 GRANTS ---
    {'claim_id': 'SUST25_CEC_GRANTS', 'doc_id': 'sust_2025', 'page': 17, 'value': 592500, 'description': '$592,500 in NYSERDA Clean Energy Communities grants earned', 'verbatim_quote': 'Earned $592,500 in CEC grants from the state'},
    {'claim_id': 'SUST25_TOWNHOUSE_GRANT', 'doc_id': 'sust_2025', 'page': 18, 'value': 457500, 'description': '$457,500 allocated to 321 Bedford Rd Town House retrofits', 'verbatim_quote': '$457,500 allocated to 321 Bedford Rd Project'},

    # --- 2027 BUDGET PPTX TEXT + VISUAL SLIDE IMAGE PROVENANCE ---
    {'claim_id': 'PPT27_NYSHIP_GROWTH', 'doc_id': 'ppt_2027', 'page': 9, 'value': 56.2, 'description': 'NYSHIP single up 56.2% and family up 53.4% since 2020', 'verbatim_quote': 'single coverage increasing 56.2% and family coverage increasing 53.4% since 2020'},
    {'claim_id': 'PPT27_PFRS_2028', 'doc_id': 'ppt_2027', 'page': 11, 'value': 37.4, 'description': 'ERS 14.6% to 17.3% and PFRS 23.5% to 37.4% by 2028', 'verbatim_quote': 'ERS rates rising from 14.6% in 2020 to 17.3% in 2028 and PFRS rates climbing from 23.5% to 37.4%'},
    {'claim_id': 'PPT27_SLIDE9_NYSHIP_TABLE', 'doc_id': 'ppt_2027', 'page': 9, 'extraction_mode': 'visual_slide_image', 'slide_media': rels.get(9, [None])[0], 'value': 43965, 'description': '2026 NYSHIP Family $43,965 / Single $19,338 from embedded slide 9 image'},
    {'claim_id': 'PPT27_SLIDE12_BH_TAXBILL', 'doc_id': 'ppt_2027', 'page': 12, 'extraction_mode': 'visual_slide_image', 'slide_media': rels.get(12, [None])[0], 'value': 3892.84, 'description': 'Median Bedford Hills ($72,165 AV) 2027 Town Tax $3,892.84 & School/County/Fire/Library rates from embedded slide 12 table image'},
    {'claim_id': 'PPT27_SLIDE15_GF_SPLIT', 'doc_id': 'ppt_2027', 'page': 15, 'extraction_mode': 'visual_slide_image', 'slide_media': rels.get(15, [None])[0], 'value': 12566921, 'description': '2027 General Fund Personal Services $12,566,921 / Benefits $10,422,666 from slide 15 image'},
    {'claim_id': 'PPT27_SLIDE17_HW_SPLIT', 'doc_id': 'ppt_2027', 'page': 17, 'extraction_mode': 'visual_slide_image', 'slide_media': rels.get(17, [None])[0], 'value': 3001917, 'description': '2027 Highway Fund Personal Services $3,001,917 / Matls/Supplies/Utilities $3,344,444 from slide 17 image'},

    # --- 2020-2024 SCANNED ADOPTED BUDGET PDFs (HIGH-RES VISUALLY VERIFIED & SHA-256 LOCKED) ---
    {'claim_id': 'BUD20_SCAN_TAXCAP', 'doc_id': 'budget_2020_adopted', 'page': 4, 'extraction_mode': 'visual_scanned_pdf', 'value': 25984733, 'description': '2020 Adopted All-Funds Approp $40,943,398 | Levy $25,984,733 | Cap $25,986,311 | Headroom $1,578 (high-res verified p.3-4)'},
    {'claim_id': 'BUD21_SCAN_TAXCAP', 'doc_id': 'budget_2021_adopted', 'page': 7, 'extraction_mode': 'visual_scanned_pdf', 'value': 26851623, 'description': '2021 Adopted All-Funds Approp $40,734,451 | Levy $26,851,623 | Cap $26,871,029 | Headroom $19,407 (high-res verified p.6-7)'},
    {'claim_id': 'BUD22_SCAN_TAXCAP', 'doc_id': 'budget_2022_adopted', 'page': 4, 'extraction_mode': 'visual_scanned_pdf', 'value': 27504235, 'description': '2022 Adopted All-Funds Approp $42,277,260 | Levy $27,504,235 | Cap $27,704,543 | Headroom $200,308 (high-res verified p.3-4)'},
    {'claim_id': 'BUD23_SCAN_TAXCAP', 'doc_id': 'budget_2023_adopted', 'page': 4, 'extraction_mode': 'visual_scanned_pdf', 'value': 28285078, 'description': '2023 Adopted All-Funds Approp $44,175,478 | Levy $28,285,078 | Cap $28,302,022 | Headroom $16,944 (high-res verified p.4)'},
    {'claim_id': 'BUD24_SCAN_TAXCAP', 'doc_id': 'budget_2024_adopted', 'page': 4, 'extraction_mode': 'visual_scanned_pdf', 'value': 29375569, 'description': '2024 Adopted All-Funds Approp $46,307,005 | Levy $29,375,569 | Cap $29,418,811 | Headroom $43,242 (high-res verified p.4)'},
]

# Keep exact verified slide numbers (17 for $592,500, 18 for $457,500)

out_ev = {
    'schema_version': 'bedford-evidence-v1.0',
    'documents': documents,
    'claims': claims
}
(HARNESS / 'bedford_evidence.json').write_text(json.dumps(out_ev, indent=2), encoding='utf-8')
print(f'Wrote bedford_evidence.json ({len(documents)} documents, {len(claims)} claims)')
