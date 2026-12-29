import json
import os
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE = os.path.dirname(os.path.abspath(__file__))

# =============================================================================
# 1. VERIFIED AUDITED DATA (2021-2025, from PKF O'Connor Davies Audited FS)
# =============================================================================

# Government-Wide Statement of Net Position (Governmental Activities)
gw_net_pos = {
    2021: {
        'cash_inv': 32728023, 'taxes_rec': 875417, 'other_curr': 703543 + 1855608 + 688179,
        'net_pension_asset': 0, 'cap_nondep': 69694240, 'cap_dep_net': 34142981,
        'total_assets': 140687991,
        'def_out_pension': 13358167, 'def_out_opeb': 12234066, 'total_def_out': 25592233,
        'curr_liab': 2813141 + 862246 + 96504 + 233386 + 1470192 + 299005,
        'bans': 0, 'lt_due_1yr': 4422396, 'lt_due_gt1yr': 141231778,
        'total_liab': 151428648,
        'def_in_pension': 13364567, 'def_in_opeb': 8866654, 'total_def_in': 22231221,
        'net_inv_cap': 63414260, 'restricted_np': 47700 + 6280 + 1645555 + 1232911 + 240165,
        'unrestricted_np': -73966516, 'total_net_pos': -7379645,
        # Reconciliation components
        'go_bonds': 46921395, 'bond_premium': 893685, 'comp_abs': 3506878,
        'npl_ers': 20913, 'npl_pfrs': 2380458, 'opeb_liab': 91930845,
        'gw_rev': 6370654 + 963679 + 7499919 + 34456683,
        'gw_exp': 41178088, 'gw_chg_np': 8112847,
    },
    2022: {
        'cash_inv': 36005857, 'taxes_rec': 830209, 'other_curr': 760980 + 692528 + 1334612 + 573805,
        'net_pension_asset': 1723203, 'cap_nondep': 73129411, 'cap_dep_net': 33103343,
        'total_assets': 148153948,
        'def_out_pension': 10259852, 'def_out_opeb': 15758238, 'total_def_out': 26018090,
        'curr_liab': 2199701 + 1095309 + 76880 + 78721 + 3375926 + 243617,
        'bans': 0, 'lt_due_1yr': 3937001, 'lt_due_gt1yr': 113761134,
        'total_liab': 124768289,
        'def_in_pension': 12295131, 'def_in_opeb': 31592897, 'total_def_in': 43888028,
        'net_inv_cap': 66019656, 'restricted_np': 47841 + 6280 + 2096742 + 874467 + 240579,
        'unrestricted_np': -63769844, 'total_net_pos': 5515721,
        'go_bonds': 42849999, 'bond_premium': 841001, 'comp_abs': 1917748,
        'npl_ers': -1723203, 'npl_pfrs': 719961, 'opeb_liab': 71369426,
        'gw_rev': 7841126 + 2616326 + 889317 + 36087254,
        'gw_exp': 34538657, 'gw_chg_np': 12895366,
    },
    2023: {
        'cash_inv': 42913914, 'taxes_rec': 970650, 'other_curr': 796533 + 873228 + 1352243 + 618071,
        'net_pension_asset': 0, 'cap_nondep': 72911850, 'cap_dep_net': 35225813,
        'total_assets': 155662302,
        'def_out_pension': 10206641, 'def_out_opeb': 14757158, 'total_def_out': 24963799,
        'curr_liab': 4090727 + 1266811 + 6075 + 164317 + 3029105 + 290614,
        'bans': 0, 'lt_due_1yr': 7108001, 'lt_due_gt1yr': 135685803,
        'total_liab': 151641453,
        'def_in_pension': 594071, 'def_in_opeb': 21587280, 'total_def_in': 22181351,
        'net_inv_cap': 67783439, 'restricted_np': 48664 + 6280 + 2577632 + 987546 + 253080,
        'unrestricted_np': -64853344, 'total_net_pos': 6803297,
        'go_bonds': 45639998, 'bond_premium': 1053652, 'comp_abs': 2176180,
        'npl_ers': 4875774, 'npl_pfrs': 7705392, 'opeb_liab': 81342808,
        'gw_rev': 7872729 + 1221736 + 765281 + 35769043,
        'gw_exp': 44341213, 'gw_chg_np': 1287576,
    },
    2024: {
        'cash_inv': 39750416, 'taxes_rec': 1829962, 'other_curr': 964789 + 1711055 + 1266560 + 732136,
        'net_pension_asset': 0, 'cap_nondep': 76482796, 'cap_dep_net': 46549010,
        'total_assets': 169286724,
        'def_out_pension': 9735319, 'def_out_opeb': 9359800, 'total_def_out': 19095119,
        'curr_liab': 2445861 + 1562853 + 72933 + 3069856 + 303233,
        'bans': 1565000, 'lt_due_1yr': 7077001, 'lt_due_gt1yr': 125026858,
        'total_liab': 141123595,
        'def_in_pension': 4034869, 'def_in_opeb': 16901978, 'total_def_in': 20936847,
        'net_inv_cap': 83903820, 'restricted_np': 50275 + 6280 + 1634224 + 1096618 + 265292,
        'unrestricted_np': -60635108, 'total_net_pos': 26321401,
        'go_bonds': 41249997, 'bond_premium': 964488, 'comp_abs': 2068528,
        'npl_ers': 3492712, 'npl_pfrs': 6317335, 'opeb_liab': 78010799,
        'gw_rev': 8838719 + 1498017 + 14274270 + 37083617,
        'gw_exp': 42103392, 'gw_chg_np': 19591231,
    },
    2025: {
        'cash_inv': 40702674 + 1016731, 'taxes_rec': 1780474, 'other_curr': 47398716 - (40702674 + 1016731) - 1780474,
        'net_pension_asset': 0, 'cap_nondep': 82117728, 'cap_dep_net': 46127863,
        'total_assets': 175644307,
        'def_out_pension': 8454382, 'def_out_opeb': 7617914, 'total_def_out': 16072296,
        'curr_liab': 6565840 - 1252000,
        'bans': 1252000, 'lt_due_1yr': 7480297, 'lt_due_gt1yr': 138301328 - 7480297,
        'total_liab': 144867168,
        'def_in_pension': 974938, 'def_in_opeb': 10196880, 'total_def_in': 11171818,
        'net_inv_cap': 88573993, 'restricted_np': 45509 + 6280 + 1433267 + 1724874 + 284198,
        'unrestricted_np': -56390504, 'total_net_pos': 35677617,
        'go_bonds': 43015296, 'bond_premium': 1325577, 'comp_abs': 2050988,
        'npl_ers': 3797686, 'npl_pfrs': 7164225, 'opeb_liab': 80947556,
        'gw_rev': 51415535, 'gw_exp': 42059319, 'gw_chg_np': 9356216,
    },
}

# Governmental Funds Statements (2021-2025)
gov_funds = {
    2021: {
        'gf_rev': 25674725, 'gf_exp': 21292571, 'gf_ofs': -1199633, 'gf_chg': 3182521,
        'gf_fb_end': 12560189, 'gf_unassigned': 9937398, 'gf_assigned': 291604, 'gf_restricted': 1800536, 'gf_nonspend': 530651,
        'gf_cash': 13723675, 'gf_tax_liens': 564437, 'gf_def_tax': 653592,
        'hw_rev': 8338247, 'hw_exp': 6649572, 'hw_ofs': -1127362, 'hw_chg': 561313, 'hw_fb_end': 4629771, 'hw_cash': 4646610,
        'sd_rev': 7965745, 'sd_exp': 6201827, 'sd_ofs': -1848683, 'sd_chg': -84765, 'sd_fb_end': 5256614, 'sd_cash': 4749291,
        'cap_rev': 7880488, 'cap_exp': 14596495, 'cap_ofs': 12943200, 'cap_chg': 6227193, 'cap_fb_end': 7392119, 'cap_cash': 8725431,
        'ds_rev': 3586, 'ds_exp': 4378322, 'ds_ofs': 4519318, 'ds_chg': 144582, 'ds_fb_end': 642851, 'ds_cash': 642851,
        'nm_fb_end': 240165,
        'tot_rev': 49901275, 'tot_exp': 53224982, 'tot_ofs': 13286840, 'tot_chg': 9963133, 'tot_fb_end': 30721709,
        'tot_cash': 32728023, 'ds_prin': 3195000, 'ds_int': 1201272,
        'tot_emp_ben': 9173784, 'ers_paid': 1265033, 'pfrs_paid': 1397001, 'opeb_paid': 2025389,
        'sales_tax': 4144716, 'mortgage_tax': 1870523, 'safety_insp': 914497, 'inv_earn_gf': 6291,
        'parking_gf': 594741, 'fines_gf': 394382, 'gf_police': 6208787, 'gf_libraries': 1452662, 'gf_health_ins': 3381616,
        'arpa_gf': 0, 'bonds_issued': 12926400,
    },
    2022: {
        'gf_rev': 27146598, 'gf_exp': 21658976, 'gf_ofs': -2023015, 'gf_chg': 3464607,
        'gf_fb_end': 16024796, 'gf_unassigned': 12710409, 'gf_assigned': 610096, 'gf_restricted': 2252016, 'gf_nonspend': 452275,
        'gf_cash': 17995844, 'gf_tax_liens': 574679, 'gf_def_tax': 703872,
        'hw_rev': 10503601, 'hw_exp': 7913559, 'hw_ofs': -981373, 'hw_chg': 1608669, 'hw_fb_end': 6238440, 'hw_cash': 5936097,
        'sd_rev': 8247793, 'sd_exp': 6108715, 'sd_ofs': -1760805, 'sd_chg': 378273, 'sd_fb_end': 5634887, 'sd_cash': 5420028,
        'cap_rev': 676984, 'cap_exp': 3832101, 'cap_ofs': 7000, 'cap_chg': -3148117, 'cap_fb_end': 4244002, 'cap_cash': 6104804,
        'ds_rev': 11448, 'ds_exp': 5142436, 'ds_ofs': 4771659, 'ds_chg': -359329, 'ds_fb_end': 283522, 'ds_cash': 283522,
        'nm_fb_end': 241935,
        'tot_rev': 46604177, 'tot_exp': 44671770, 'tot_ofs': 13466, 'tot_chg': 1945873, 'tot_fb_end': 32667582,
        'tot_cash': 36005857, 'ds_prin': 4071396, 'ds_int': 1071040,
        'tot_emp_ben': 9395131, 'ers_paid': 1045406, 'pfrs_paid': 1357767, 'opeb_paid': 2293639,
        'sales_tax': 4488192, 'mortgage_tax': 1723608, 'safety_insp': 1326987, 'inv_earn_gf': 136456,
        'parking_gf': 730845, 'fines_gf': 414643, 'gf_police': 6190103, 'gf_libraries': 1552662, 'gf_health_ins': 3674726,
        'arpa_gf': 207000, 'bonds_issued': 0,
    },
    2023: {
        'gf_rev': 27440177, 'gf_exp': 23281460, 'gf_ofs': -1826579, 'gf_chg': 2332138,
        'gf_fb_end': 18356934, 'gf_unassigned': 14640137, 'gf_assigned': 482187, 'gf_restricted': 2738787, 'gf_nonspend': 495823,
        'gf_cash': 20233439, 'gf_tax_liens': 691113, 'gf_def_tax': 906326,
        'hw_rev': 9052821, 'hw_exp': 7026922, 'hw_ofs': -1193567, 'hw_chg': 832332, 'hw_fb_end': 7070772, 'hw_cash': 7141919,
        'sd_rev': 8190184, 'sd_exp': 6497752, 'sd_ofs': -1652482, 'sd_chg': 39950, 'sd_fb_end': 5674837, 'sd_cash': 5387719,
        'cap_rev': 691014, 'cap_exp': 5433544, 'cap_ofs': 6837951, 'cap_chg': 2095421, 'cap_fb_end': 6339423, 'cap_cash': 9809690,
        'ds_rev': 44719, 'ds_exp': 4666755, 'ds_ofs': 4702034, 'ds_chg': 79998, 'ds_fb_end': 363520, 'ds_cash': 85037,
        'nm_fb_end': 255792,
        'tot_rev': 45465503, 'tot_exp': 46939164, 'tot_ofs': 6867357, 'tot_chg': 5393696, 'tot_fb_end': 38061278,
        'tot_cash': 42913914, 'ds_prin': 3745001, 'ds_int': 921754,
        'tot_emp_ben': 10088924, 'ers_paid': 1027548, 'pfrs_paid': 1398833, 'opeb_paid': 2480250,
        'sales_tax': 4498590, 'mortgage_tax': 834065, 'safety_insp': 1139750, 'inv_earn_gf': 772171,
        'parking_gf': 823515, 'fines_gf': 605672, 'gf_police': 6530448, 'gf_libraries': 1652662, 'gf_health_ins': 4374021,
        'arpa_gf': 112061, 'bonds_issued': 6535000,
    },
    2024: {
        'gf_rev': 27762240, 'gf_exp': 25098104, 'gf_ofs': -3742914, 'gf_chg': -1078778,
        'gf_fb_end': 17278156, 'gf_unassigned': 14120154, 'gf_assigned': 728217, 'gf_restricted': 1799287, 'gf_nonspend': 630498,
        'gf_cash': 19422131, 'gf_tax_liens': 1344923, 'gf_def_tax': 1740480,
        'hw_rev': 9796031, 'hw_exp': 7709533, 'hw_ofs': -1520772, 'hw_chg': 565726, 'hw_fb_end': 7636498, 'hw_cash': 7527547,
        'sd_rev': 8972131, 'sd_exp': 7389904, 'sd_ofs': -1759266, 'sd_chg': -177039, 'sd_fb_end': 5497798, 'sd_cash': 4984697,
        'cap_rev': 14144157, 'cap_exp': 17388843, 'cap_ofs': 1556762, 'cap_chg': -1687924, 'cap_fb_end': 4651499, 'cap_cash': 7050045,
        'ds_rev': 116696, 'ds_exp': 5501926, 'ds_ofs': 5484418, 'ds_chg': 99188, 'ds_fb_end': 462708, 'ds_cash': 481215,
        'nm_fb_end': 271276,
        'tot_rev': 60842241, 'tot_exp': 63123812, 'tot_ofs': 18228, 'tot_chg': -2263343, 'tot_fb_end': 35797935,
        'tot_cash': 39751438, 'ds_prin': 4390001, 'ds_int': 1111925,
        'tot_emp_ben': 11157862, 'ers_paid': 1290473, 'pfrs_paid': 1521529, 'opeb_paid': 2940682,
        'sales_tax': 4644328, 'mortgage_tax': 665276, 'safety_insp': 1378563, 'inv_earn_gf': 1039541,
        'parking_gf': 782387, 'fines_gf': 651939, 'gf_police': 6989591, 'gf_libraries': 1703662, 'gf_health_ins': 4897835,
        'arpa_gf': 116535, 'bonds_issued': 0,
    },
    2025: {
        'gf_rev': 30691552, 'gf_exp': 26228848, 'gf_ofs': -3240343, 'gf_chg': 1222361,
        'gf_fb_end': 18500517, 'gf_unassigned': 15537071, 'gf_assigned': 672133, 'gf_restricted': 1595617, 'gf_nonspend': 695696,
        'gf_cash': 19239380 + 1016731, 'gf_tax_liens': 1519900, 'gf_def_tax': 1637671,
        'hw_rev': 9816921, 'hw_exp': 7837356, 'hw_ofs': -1490306, 'hw_chg': 489259, 'hw_fb_end': 8125757, 'hw_cash': 8735760,
        'sd_rev': 9196574, 'sd_exp': 7582558, 'sd_ofs': -1865678, 'sd_chg': -251662, 'sd_fb_end': 5246136, 'sd_cash': 4858546,
        'cap_rev': 1241594, 'cap_exp': 7228103, 'cap_ofs': 7570935, 'cap_chg': 1584426, 'cap_fb_end': 6235925, 'cap_cash': 6924349,
        'ds_rev': 185746, 'ds_exp': 4961508, 'ds_ofs': 5392025, 'ds_chg': 616263, 'ds_fb_end': 1078971, 'ds_cash': 648454,
        'nm_fb_end': 315389,
        'tot_rev': 51317528, 'tot_exp': 53979401, 'tot_ofs': 6366633, 'tot_chg': 3704760, 'tot_fb_end': 39502695,
        'tot_cash': 40702674 + 1016731, 'ds_prin': 3970001, 'ds_int': 1055338,
        'tot_emp_ben': 11603210, 'ers_paid': 1524500, 'pfrs_paid': 1809581, 'opeb_paid': 2970399,
        'sales_tax': 4851581, 'mortgage_tax': 1125012, 'safety_insp': 1381875, 'inv_earn_gf': 680667,
        'parking_gf': 903389, 'fines_gf': 729791, 'gf_police': 7128087, 'gf_libraries': 1789101, 'gf_health_ins': 4867832,
        'arpa_gf': 1176800, 'bonds_issued': 5735300,
    },
}

# =============================================================================
# 2. BUDGET & TAX CAP SERIES (2018-2027, Adopted 2018-2026 & Tentative 2027)
# =============================================================================
# Town-Wide Combined Funds (General + Highway + Open Space) from 2026/2027 Budget Tax Analysis tables
townwide_budget = {
    2018: {'exp': 29693208, 'rev': 9082646,  'app_fb': 350000, 'levy': 20260562, 'av': 587836834, 'rate': 34.4663},
    2019: {'exp': 31191885, 'rev': 9777546,  'app_fb': 350000, 'levy': 21064339, 'av': 590181207, 'rate': 35.6913},
    2020: {'exp': 32462619, 'rev': 10506996, 'app_fb': 200000, 'levy': 21755623, 'av': 591460491, 'rate': 36.7829},
    2021: {'exp': 32159380, 'rev': 9393282,  'app_fb': 0,      'levy': 22766098, 'av': 592475504, 'rate': 38.4254},
    2022: {'exp': 33706210, 'rev': 9827523,  'app_fb': 350000, 'levy': 23528687, 'av': 594646894, 'rate': 39.5675},
    2023: {'exp': 35434268, 'rev': 10276267, 'app_fb': 850000, 'levy': 24308001, 'av': 598479131, 'rate': 40.6163},
    2024: {'exp': 37193065, 'rev': 11176356, 'app_fb': 700000, 'levy': 25316709, 'av': 601012902, 'rate': 42.1234},
    2025: {'exp': 38391406, 'rev': 11829145, 'app_fb': 700000, 'levy': 25862261, 'av': 604849342, 'rate': 42.7582},
    2026: {'exp': 38246652, 'rev': 12949371, 'app_fb': 600000, 'levy': 24697281, 'av': 606998137, 'rate': 40.6876}, # Excl $1,754,772 Libraries
    2027: {'exp': 39410095, 'rev': 13540167, 'app_fb': 600000, 'levy': 25269928, 'av': 606760516, 'rate': 41.6473}, # Tentative
}

# All-Funds Budget & Tax Cap (including Special Districts) verified from 2020-2027 Tax Cap schedules
all_funds_taxcap = {
    2019: {'tot_approp': None,     'tot_levy': 25251132, 'cap_limit': None,     'headroom': None},
    2020: {'tot_approp': 40943398, 'tot_levy': 25984733, 'cap_limit': 25986311, 'headroom': 1578},
    2021: {'tot_approp': 40734451, 'tot_levy': 26851623, 'cap_limit': 26871029, 'headroom': 19407},
    2022: {'tot_approp': 42277260, 'tot_levy': 27504235, 'cap_limit': 27704543, 'headroom': 200308},
    2023: {'tot_approp': 44175478, 'tot_levy': 28285078, 'cap_limit': 28302022, 'headroom': 16944},
    2024: {'tot_approp': 46307005, 'tot_levy': 29375569, 'cap_limit': 29418811, 'headroom': 43242},
    2025: {'tot_approp': 47534497, 'tot_levy': 30189657, 'cap_limit': 30452366, 'headroom': 262709},
    2026: {'tot_approp': 47598369, 'tot_levy': 29184263, 'cap_limit': 31494500, 'headroom': 2310237, 'levy_with_lib': 30939035},
    2027: {'tot_approp': 49227533, 'tot_levy': 29929755, 'cap_limit': 30505517, 'headroom': 575762},
}

# Debt Service Schedule (as of 12/31/2025)
debt_sched = [
    ('2026', 4275297, 1114394),
    ('2027', 4089997, 1021095),
    ('2028', 4139999, 921605),
    ('2029', 3885000, 825172),
    ('2030', 3934998, 736479),
    ('2031-2035', 12875005, 2437196),
    ('2036-2040', 6460000, 902306),
    ('2041-2045', 2800000, 227744),
    ('2046-2050', 510000, 22959),
    ('2051', 45000, 563),
]

# OPEB 8-Year RSI (2018-2025)
opeb_rsi = {
    2018: {'tol': 76858494, 'payroll': 12845141, 'dr': 3.64, 'ben_pmts': 2183858, 'svc': 1268247, 'int': 2879363},
    2019: {'tol': 77349907, 'payroll': 13151441, 'dr': 3.26, 'ben_pmts': 2281201, 'svc': 1188413, 'int': 2756131},
    2020: {'tol': 91730978, 'payroll': 13758745, 'dr': 1.93, 'ben_pmts': 2101596, 'svc': 1266249, 'int': 2487351},
    2021: {'tol': 91930845, 'payroll': 13789760, 'dr': 2.25, 'ben_pmts': 2025389, 'svc': 1333463, 'int': 1750863},
    2022: {'tol': 71369426, 'payroll': 13635021, 'dr': 4.31, 'ben_pmts': 2293639, 'svc': 1331231, 'int': 2042641},
    2023: {'tol': 81342808, 'payroll': 14022217, 'dr': 4.00, 'ben_pmts': 2480250, 'svc': 1224864, 'int': 3022573},
    2024: {'tol': 78010799, 'payroll': 15183678, 'dr': 4.28, 'ben_pmts': 2940682, 'svc': 1492751, 'int': 3194899},
    2025: {'tol': 80947556, 'payroll': 15657895, 'dr': 4.43, 'ben_pmts': 2970399, 'svc': 1237077, 'int': 3328243},
}

# =============================================================================
# 3. RECONCILIATION CHECKS
# =============================================================================
print('=== AUTOMATED RECONCILIATION CHECKS ===')
for yr in range(2021, 2026):
    g = gw_net_pos[yr]
    calc_np = g['total_assets'] + g['total_def_out'] - g['total_liab'] - g['total_def_in']
    assert calc_np == g['total_net_pos'], f"GW Net Position mismatch {yr}: {calc_np} vs {g['total_net_pos']}"
    calc_np_parts = g['net_inv_cap'] + g['restricted_np'] + g['unrestricted_np']
    assert calc_np_parts == g['total_net_pos'], f"GW NP parts mismatch {yr}: {calc_np_parts} vs {g['total_net_pos']}"
    calc_chg = g['gw_rev'] - g['gw_exp']
    assert calc_chg == g['gw_chg_np'], f"GW Change NP mismatch {yr}: {calc_chg} vs {g['gw_chg_np']}"

    f = gov_funds[yr]
    assert f['gf_rev'] - f['gf_exp'] + f['gf_ofs'] == f['gf_chg'], f"GF change mismatch {yr}"
    assert f['gf_unassigned'] + f['gf_assigned'] + f['gf_restricted'] + f['gf_nonspend'] == f['gf_fb_end'], f"GF FB parts mismatch {yr}"
    assert f['hw_rev'] - f['hw_exp'] + f['hw_ofs'] == f['hw_chg'], f"HW change mismatch {yr}"
    assert f['sd_rev'] - f['sd_exp'] + f['sd_ofs'] == f['sd_chg'], f"SD change mismatch {yr}"
    assert f['tot_rev'] - f['tot_exp'] + f['tot_ofs'] == f['tot_chg'], f"Total Gov change mismatch {yr}"
    assert f['gf_fb_end'] + f['hw_fb_end'] + f['sd_fb_end'] + f['cap_fb_end'] + f['ds_fb_end'] + f['nm_fb_end'] == f['tot_fb_end'], f"Sum FB mismatch {yr}"

    if yr > 2021:
        assert gov_funds[yr-1]['tot_fb_end'] + f['tot_chg'] == f['tot_fb_end'], f"Roll-forward FB mismatch {yr}"
        assert gov_funds[yr-1]['gf_fb_end'] + f['gf_chg'] == f['gf_fb_end'], f"GF roll-forward mismatch {yr}"

# Debt schedule reconciliation
tot_p = sum(x[1] for x in debt_sched)
tot_i = sum(x[2] for x in debt_sched)
assert tot_p == gw_net_pos[2025]['go_bonds'], f"Debt prin mismatch: {tot_p}"
assert tot_i == 8209513, f"Debt int mismatch: {tot_i}"
print('ALL 45+ ACCOUNTING & ROLL-FORWARD CHECKS PASSED WITH ZERO DISCREPANCIES!\n')

# =============================================================================
# 4. COMPUTE KEY MUNI FINANCE METRICS & ANALYTICS
# =============================================================================
POP = 18468  # Per S&P 2023 report (2022 estimate)
MV_2023 = 6427173000  # Per S&P 2023 report ($6.427B)
# Implied equalization rate in 2023: AV $598.48M / MV $6,427.17M = 9.31%

print('=== KEY MUNICIPAL CREDIT METRICS (2021-2025 AUDITED) ===')
metrics = {}
for yr in range(2021, 2026):
    g = gw_net_pos[yr]
    f = gov_funds[yr]
    op_exp_tot = f['tot_exp'] - f['cap_exp']  # Governmental operating + debt service exp (excl. Capital Projects outlay)
    ds_tot = f['ds_prin'] + f['ds_int']
    npl_net = max(0, g['npl_ers']) + max(0, g['npl_pfrs'])
    direct_debt = g['go_bonds'] + g['bond_premium'] + g['bans']
    tot_lt_oblig = g['go_bonds'] + g['bond_premium'] + g['bans'] + g['comp_abs'] + npl_net + g['opeb_liab']
    fixed_costs = ds_tot + f['ers_paid'] + f['pfrs_paid'] + f['opeb_paid']
    gf_tot_uses = f['gf_exp'] + abs(min(0, f['gf_ofs']))
    # S&P-style Available Reserves (General Fund Assigned + Unassigned; or GF Unassigned + Assigned + HW/SD Assigned)
    gf_avail = f['gf_unassigned'] + f['gf_assigned']
    non_cap_fb = f['tot_fb_end'] - f['cap_fb_end']

    m = {
        'gf_unassigned_pct_exp': f['gf_unassigned'] / f['gf_exp'] * 100,
        'gf_unassigned_pct_uses': f['gf_unassigned'] / gf_tot_uses * 100,
        'gf_avail_pct_exp': gf_avail / f['gf_exp'] * 100,
        'gf_tot_fb_pct_uses': f['gf_fb_end'] / gf_tot_uses * 100,
        'hw_fb_pct_exp': f['hw_fb_end'] / f['hw_exp'] * 100,
        'non_cap_fb': non_cap_fb,
        'cash_pct_tot_exp': f['tot_cash'] / f['tot_exp'] * 100,
        'cash_pct_op_exp': f['tot_cash'] / op_exp_tot * 100,
        'cash_pct_ds': f['tot_cash'] / ds_tot * 100,
        'days_cash_op': f['tot_cash'] / (op_exp_tot / 365.0),
        'ds_pct_op_exp': ds_tot / op_exp_tot * 100,
        'ds_pct_tot_exp': ds_tot / f['tot_exp'] * 100,
        'pension_pct_op_exp': (f['ers_paid'] + f['pfrs_paid']) / op_exp_tot * 100,
        'opeb_pct_op_exp': f['opeb_paid'] / op_exp_tot * 100,
        'fixed_cost_total': fixed_costs,
        'fixed_cost_pct_op_exp': fixed_costs / op_exp_tot * 100,
        'direct_debt': direct_debt,
        'direct_debt_per_cap': direct_debt / POP,
        'tot_lt_oblig': tot_lt_oblig,
        'tot_lt_oblig_per_cap': tot_lt_oblig / POP,
        'opeb_pct_tot_lt': g['opeb_liab'] / tot_lt_oblig * 100,
        'tax_lien_pct_levy': f['gf_tax_liens'] / all_funds_taxcap[yr]['tot_levy'] * 100,
        'op_exp_tot': op_exp_tot,
        'ds_tot': ds_tot,
        'npl_net': npl_net,
    }
    metrics[yr] = m
    print(f"FY{yr}: GF Unass FB=${f['gf_unassigned']:>10,} ({m['gf_unassigned_pct_exp']:5.1f}% GF exp | {m['gf_unassigned_pct_uses']:5.1f}% uses) | "
          f"Tot Cash=${f['tot_cash']:>10,} ({m['days_cash_op']:5.0f} DCOH) | "
          f"GO+BAN=${g['go_bonds']+g['bans']:>10,} | NPL=${npl_net:>10,} | OPEB=${g['opeb_liab']:>10,} | "
          f"FixedCost={m['fixed_cost_pct_op_exp']:4.1f}% op exp")

# Debt amortization speed (as of 12/31/2025)
p_5yr = sum(x[1] for x in debt_sched[:5])
p_10yr = sum(x[1] for x in debt_sched[:6])
print(f"\nDebt Amortization (12/31/2025): 5-yr = ${p_5yr:,} ({p_5yr/tot_p*100:.1f}%), 10-yr = ${p_10yr:,} ({p_10yr/tot_p*100:.1f}%)")

# Tax Levy CAGRs
levy_19 = all_funds_taxcap[2019]['tot_levy']
levy_25 = all_funds_taxcap[2025]['tot_levy']
levy_26_with_lib = all_funds_taxcap[2026]['levy_with_lib']
levy_27_with_lib = all_funds_taxcap[2027]['tot_levy'] + 1754772
cagr_19_25 = ((levy_25 / levy_19) ** (1/6) - 1) * 100
cagr_19_27_adj = ((levy_27_with_lib / levy_19) ** (1/8) - 1) * 100
print(f"All-Funds Tax Levy CAGR 2019-2025: {cagr_19_25:.2f}% | 2019-2027 (Library-Adjusted): {cagr_19_27_adj:.2f}%")

# 2023 Five-Year Financial Projection vs Actuals (General Fund)
proj_gf = {
    2023: {'rev': 25852512, 'exp_uses': 25852512, 'unrest_fb': 12232549},
    2024: {'rev': 26830140, 'exp_uses': 26809121, 'unrest_fb': 12224102},
    2025: {'rev': 27566704, 'exp_uses': 27741162, 'unrest_fb': 12019884},
}
print("\n=== 2023 FIVE-YEAR PROJECTION vs ACTUALS (GENERAL FUND) ===")
for yr in [2023, 2024, 2025]:
    f = gov_funds[yr]
    act_unrest = f['gf_unassigned'] + f['gf_assigned']
    p = proj_gf[yr]
    print(f"FY{yr}: Proj Rev=${p['rev']:,} vs Act=${f['gf_rev']:,} (var +${f['gf_rev']-p['rev']:,}) | "
          f"Proj Unrest FB=${p['unrest_fb']:,} vs Act=${act_unrest:,} (beat by +${act_unrest-p['unrest_fb']:,})")

# Long-Term Liabilities Stress Test (2025)
print("\n=== 2025 LONG-TERM LIABILITIES STRESS TEST ===")
base_debt = 43015296 + 1325577 + 1252000 + 2050988  # GO + Prem + BAN + CompAbs
base_pen = 3797686 + 7164225
base_opeb = 80947556
stress_pen_minus1 = 10990981 + 15106072  # -1% DR (4.9%)
stress_opeb_minus1dr = 92903152          # -1% DR (3.43%)
stress_opeb_plus1hc = 93466088           # +1% HC trend (8%->5.5%)
print(f"Base Case Total LT Obligations (incl BAN): ${base_debt + base_pen + base_opeb:,} (${(base_debt+base_pen+base_opeb)/POP:,.0f}/cap)")
print(f"Rate Shock (-100 bps DR on Pension & OPEB): ${base_debt + stress_pen_minus1 + stress_opeb_minus1dr:,} (+${(stress_pen_minus1-base_pen)+(stress_opeb_minus1dr-base_opeb):,})")
print(f"Medical Inflation Shock (+100 bps HC Trend on OPEB): ${base_debt + base_pen + stress_opeb_plus1hc:,} (+${stress_opeb_plus1hc-base_opeb:,})")

# =============================================================================
# 5. BUILD INSTITUTIONAL MULTI-TAB EXCEL WORKBOOK
# =============================================================================
wb = openpyxl.Workbook()
wb.remove(wb.active)

NAVY = '1B365D'
SLATE = '2C5282'
LIGHT_BG = 'EDF2F7'
ACCENT_BG = 'EBF8FF'
WARN_BG = 'FFF5F5'
GREEN_BG = 'F0FFF4'
WHITE = 'FFFFFF'
BORDER_COLOR = 'CBD5E0'

thin_side = Side(style='thin', color=BORDER_COLOR)
med_navy = Side(style='medium', color=NAVY)
double_bot = Side(style='double', color=NAVY)

border_cell = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
border_total = Border(top=thin_side, bottom=double_bot)
border_hdr = Border(bottom=med_navy)

font_title = Font(name='Calibri', size=14, bold=True, color=NAVY)
font_sub = Font(name='Calibri', size=10, italic=True, color='4A5568')
font_hdr = Font(name='Calibri', size=10, bold=True, color=WHITE)
font_sec = Font(name='Calibri', size=10, bold=True, color=NAVY)
font_bold = Font(name='Calibri', size=10, bold=True, color='1A202C')
font_reg = Font(name='Calibri', size=10, color='1A202C')

fill_hdr = PatternFill('solid', fgColor=NAVY)
fill_sec = PatternFill('solid', fgColor=LIGHT_BG)
fill_tot = PatternFill('solid', fgColor=ACCENT_BG)
fill_warn = PatternFill('solid', fgColor=WARN_BG)
fill_green = PatternFill('solid', fgColor=GREEN_BG)

FMT_CURR = '$#,##0;($#,##0);"-"'
FMT_PCT = '0.0%'
FMT_DEC = '#,##0.0'
FMT_INT = '#,##0'
FMT_RATE = '$#,##0.0000'

def setup_sheet(title, subtitle, col_widths):
    ws = wb.create_sheet(title)
    ws.views.sheetView[0].showGridLines = True
    ws['A1'] = title
    ws['A1'].font = font_title
    ws['A2'] = subtitle
    ws['A2'].font = font_sub
    for idx, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(idx)].width = w
    return ws

def style_header_row(ws, row, cols):
    for c in range(1, cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = font_hdr
        cell.fill = fill_hdr
        cell.alignment = Alignment(horizontal='right' if c > 1 else 'left', vertical='center', wrap_text=True)
    ws.row_dimensions[row].height = 24

def style_data_row(ws, row, cols, num_fmt=FMT_CURR, is_bold=False, fill=None, is_total=False):
    for c in range(1, cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = font_bold if (is_bold or is_total) else font_reg
        if fill:
            cell.fill = fill
        elif is_total:
            cell.fill = fill_tot
        cell.border = border_total if is_total else border_cell
        if c == 1:
            cell.alignment = Alignment(horizontal='left', vertical='center')
        else:
            cell.alignment = Alignment(horizontal='right', vertical='center')
            if num_fmt and cell.value is not None:
                cell.number_format = num_fmt

# --- TAB 1: EXECUTIVE CREDIT SCORECARD ---
ws1 = setup_sheet(
    'Executive Scorecard',
    'Town of Bedford, NY — Municipal Credit & Financial Health Summary (FY2021–FY2025 Audited + FY2026–2027 Budgets)',
    [42, 16, 16, 16, 16, 16, 14]
)
headers = ['Metric', 'FY2021', 'FY2022', 'FY2023', 'FY2024', 'FY2025', '21–25 Chg / CAGR']
ws1.append([])
ws1.append(headers)
style_header_row(ws1, 4, 7)

r = 5
def add_section(ws, row, label, ncols):
    ws.cell(row=row, column=1, value=label).font = font_sec
    for c in range(1, ncols + 1):
        ws.cell(row=row, column=c).fill = fill_sec
    return row + 1

r = add_section(ws1, r, 'A. LIQUIDITY & RESERVES (AUDITED)', 7)
rows_a = [
    ('General Fund Total Fund Balance', [gov_funds[y]['gf_fb_end'] for y in range(2021, 2026)], FMT_CURR, True, 'cagr'),
    ('General Fund Unassigned Fund Balance', [gov_funds[y]['gf_unassigned'] for y in range(2021, 2026)], FMT_CURR, True, 'cagr'),
    ('GF Unassigned FB % of GF Expenditures', [metrics[y]['gf_unassigned_pct_exp']/100 for y in range(2021, 2026)], FMT_PCT, False, 'bps'),
    ('Highway Fund Total Fund Balance', [gov_funds[y]['hw_fb_end'] for y in range(2021, 2026)], FMT_CURR, False, 'cagr'),
    ('Special Districts Fund Balance', [gov_funds[y]['sd_fb_end'] for y in range(2021, 2026)], FMT_CURR, False, 'cagr'),
    ('Total Governmental Fund Balance', [gov_funds[y]['tot_fb_end'] for y in range(2021, 2026)], FMT_CURR, True, 'cagr'),
    ('Non-Capital Fund Balance (Town Metric)', [metrics[y]['non_cap_fb'] for y in range(2021, 2026)], FMT_CURR, False, 'cagr'),
    ('Total Gov Cash & Investments', [gov_funds[y]['tot_cash'] for y in range(2021, 2026)], FMT_CURR, True, 'cagr'),
    ('Days Cash on Hand (Operating + DS)', [metrics[y]['days_cash_op'] for y in range(2021, 2026)], FMT_DEC, False, 'diff'),
]
for label, vals, fmt, bold, chg_mode in rows_a:
    ws1.cell(r, 1, label)
    for i, v in enumerate(vals, 2):
        ws1.cell(r, i, v)
    if chg_mode == 'cagr':
        ws1.cell(r, 7, f'=(F{r}/B{r})^(1/4)-1')
        ws1.cell(r, 7).number_format = FMT_PCT
    elif chg_mode == 'bps':
        ws1.cell(r, 7, f'=F{r}-B{r}')
        ws1.cell(r, 7).number_format = '+0.0%;(0.0%);0.0%'
    else:
        ws1.cell(r, 7, f'=F{r}-B{r}')
        ws1.cell(r, 7).number_format = '+0.0;(0.0);0.0'
    style_data_row(ws1, r, 7, fmt, is_bold=bold)
    # Restore col 7 format
    ws1.cell(r, 7).number_format = FMT_PCT if chg_mode == 'cagr' else ('+0.0%;(0.0%);0.0%' if chg_mode == 'bps' else '+0.0;(0.0);0.0')
    r += 1

r = add_section(ws1, r, 'B. DEBT, PENSIONS, OPEB & FIXED COSTS', 7)
rows_b = [
    ('General Obligation Bonds Payable', [gw_net_pos[y]['go_bonds'] for y in range(2021, 2026)], FMT_CURR, False, 'cagr'),
    ('Bond Anticipation Notes (BANs)', [gw_net_pos[y]['bans'] for y in range(2021, 2026)], FMT_CURR, False, 'diff'),
    ('Net Pension Liability (ERS + PFRS, net)', [gw_net_pos[y]['npl_ers'] + gw_net_pos[y]['npl_pfrs'] for y in range(2021, 2026)], FMT_CURR, False, 'diff'),
    ('Total OPEB Liability (100% Unfunded)', [gw_net_pos[y]['opeb_liab'] for y in range(2021, 2026)], FMT_CURR, True, 'cagr'),
    ('Total Long-Term Obligations (incl. BANs)', [metrics[y]['tot_lt_oblig'] for y in range(2021, 2026)], FMT_CURR, True, 'cagr'),
    ('Government-Wide Unrestricted Net Position', [gw_net_pos[y]['unrestricted_np'] for y in range(2021, 2026)], FMT_CURR, False, 'diff'),
    ('Government-Wide Total Net Position', [gw_net_pos[y]['total_net_pos'] for y in range(2021, 2026)], FMT_CURR, True, 'diff'),
    ('Total Debt Service (Principal + Interest)', [metrics[y]['ds_tot'] for y in range(2021, 2026)], FMT_CURR, False, 'cagr'),
    ('Annual Pension Contributions (ERS + PFRS)', [gov_funds[y]['ers_paid'] + gov_funds[y]['pfrs_paid'] for y in range(2021, 2026)], FMT_CURR, False, 'cagr'),
    ('Annual OPEB Pay-Go Benefit Payments', [gov_funds[y]['opeb_paid'] for y in range(2021, 2026)], FMT_CURR, False, 'cagr'),
    ('Total Fixed Costs % of Gov Operating Exp', [metrics[y]['fixed_cost_pct_op_exp']/100 for y in range(2021, 2026)], FMT_PCT, True, 'bps'),
]
for label, vals, fmt, bold, chg_mode in rows_b:
    ws1.cell(r, 1, label)
    for i, v in enumerate(vals, 2):
        ws1.cell(r, i, v)
    if chg_mode == 'cagr':
        ws1.cell(r, 7, f'=(F{r}/B{r})^(1/4)-1')
    else:
        ws1.cell(r, 7, f'=F{r}-B{r}')
    style_data_row(ws1, r, 7, fmt, is_bold=bold)
    ws1.cell(r, 7).number_format = FMT_PCT if chg_mode == 'cagr' else ('+0.0%;(0.0%);0.0%' if chg_mode == 'bps' else FMT_CURR)
    r += 1

r = add_section(ws1, r, 'C. REVENUE ENGINE & TAX COLLECTION WATCH', 7)
rows_c = [
    ('Sales Tax Distribution (Westchester County)', [gov_funds[y]['sales_tax'] for y in range(2021, 2026)], FMT_CURR, False, 'cagr'),
    ('Mortgage Recording Tax', [gov_funds[y]['mortgage_tax'] for y in range(2021, 2026)], FMT_CURR, False, 'cagr'),
    ('Safety Inspection Fees', [gov_funds[y]['safety_insp'] for y in range(2021, 2026)], FMT_CURR, False, 'cagr'),
    ('General Fund Investment Earnings', [gov_funds[y]['inv_earn_gf'] for y in range(2021, 2026)], FMT_CURR, False, 'diff'),
    ('General Fund Hospital & Medical Insurance', [gov_funds[y]['gf_health_ins'] for y in range(2021, 2026)], FMT_CURR, False, 'cagr'),
    ('General Fund Tax Liens Receivable (Watch)', [gov_funds[y]['gf_tax_liens'] for y in range(2021, 2026)], FMT_CURR, True, 'cagr'),
    ('Tax Liens % of Total Town Tax Levy', [metrics[y]['tax_lien_pct_levy']/100 for y in range(2021, 2026)], FMT_PCT, False, 'bps'),
]
for label, vals, fmt, bold, chg_mode in rows_c:
    ws1.cell(r, 1, label)
    for i, v in enumerate(vals, 2):
        ws1.cell(r, i, v)
    ws1.cell(r, 7, f'=(F{r}/B{r})^(1/4)-1' if chg_mode == 'cagr' else f'=F{r}-B{r}')
    style_data_row(ws1, r, 7, fmt, is_bold=bold, fill=fill_warn if 'Lien' in label else None)
    ws1.cell(r, 7).number_format = FMT_PCT if chg_mode == 'cagr' else ('+0.0%;(0.0%);0.0%' if chg_mode == 'bps' else FMT_CURR)
    r += 1

# --- TAB 2: GOVERNMENTAL FUNDS (5-YR AUDITED) ---
ws2 = setup_sheet(
    'Gov Funds 2021-2025',
    'Audited Governmental Funds Operating Results & Fund Balances (Modified Accrual, $)',
    [38, 16, 16, 16, 16, 16, 14]
)
ws2.append([])
ws2.append(['Fund / Line Item', 'FY2021', 'FY2022', 'FY2023', 'FY2024', 'FY2025', '4-Yr CAGR'])
style_header_row(ws2, 4, 7)
r = 5
gf_sections = [
    ('GENERAL FUND', [
        ('Total Revenues', 'gf_rev', False),
        ('Total Expenditures', 'gf_exp', False),
        ('Excess of Revenues Over Expenditures', None, True),
        ('Net Other Financing Sources (Uses)', 'gf_ofs', False),
        ('Net Change in Fund Balance', 'gf_chg', True),
        ('Ending Total Fund Balance', 'gf_fb_end', True),
        ('  of which: Unassigned Fund Balance', 'gf_unassigned', False),
        ('  of which: Restricted (incl. Open Space)', 'gf_restricted', False),
        ('  of which: Assigned', 'gf_assigned', False),
        ('  of which: Nonspendable (Prepaids)', 'gf_nonspend', False),
    ]),
    ('HIGHWAY FUND', [
        ('Total Revenues', 'hw_rev', False),
        ('Total Expenditures', 'hw_exp', False),
        ('Net Other Financing Sources (Uses)', 'hw_ofs', False),
        ('Net Change in Fund Balance', 'hw_chg', True),
        ('Ending Fund Balance', 'hw_fb_end', True),
    ]),
    ('SPECIAL DISTRICTS FUND (COMBINED)', [
        ('Total Revenues', 'sd_rev', False),
        ('Total Expenditures', 'sd_exp', False),
        ('Net Other Financing Sources (Uses)', 'sd_ofs', False),
        ('Net Change in Fund Balance', 'sd_chg', True),
        ('Ending Fund Balance', 'sd_fb_end', True),
    ]),
    ('TOTAL GOVERNMENTAL FUNDS (ALL FUNDS)', [
        ('Total Revenues', 'tot_rev', False),
        ('Total Expenditures (incl. Capital & DS)', 'tot_exp', False),
        ('  of which: Capital Outlay', 'cap_exp', False),
        ('  of which: Debt Service Principal', 'ds_prin', False),
        ('  of which: Debt Service Interest', 'ds_int', False),
        ('  of which: Employee Benefits (All Funds)', 'tot_emp_ben', False),
        ('Net Other Financing Sources (incl. Bonds)', 'tot_ofs', False),
        ('Net Change in Total Fund Balances', 'tot_chg', True),
        ('Ending Total Governmental Fund Balances', 'tot_fb_end', True),
    ]),
]
for sec_name, items in gf_sections:
    r = add_section(ws2, r, sec_name, 7)
    for lbl, key, bold in items:
        ws2.cell(r, 1, lbl)
        for i, y in enumerate(range(2021, 2026), 2):
            if key is None:
                ws2.cell(r, i, f'={get_column_letter(i)}{r-2}-{get_column_letter(i)}{r-1}')
            else:
                ws2.cell(r, i, gov_funds[y][key])
        if key not in (None, 'gf_ofs', 'gf_chg', 'hw_ofs', 'hw_chg', 'sd_ofs', 'sd_chg', 'tot_ofs', 'tot_chg'):
            ws2.cell(r, 7, f'=IF(B{r}>0,(F{r}/B{r})^(1/4)-1,0)')
        else:
            ws2.cell(r, 7, None)
        style_data_row(ws2, r, 7, FMT_CURR, is_bold=bold, is_total=('Ending Total' in lbl or 'Ending Fund Balance' in lbl))
        if ws2.cell(r, 7).value:
            ws2.cell(r, 7).number_format = FMT_PCT
        r += 1

# --- TAB 3: BUDGET & TAX CAP (2018-2027) ---
ws3 = setup_sheet(
    'Budgets & Tax Cap 2018-2027',
    '10-Year Town-Wide Budget History & All-Funds NYS Property Tax Cap Compliance (2018–2027 Tentative)',
    [12, 16, 16, 15, 16, 17, 13, 16, 16, 14]
)
ws3.append([])
ws3.append([
    'Fiscal Year', 'Town-Wide Exp', 'Town-Wide Non-Tax Rev', 'App. Fund Bal', 'Town-Wide Levy',
    'Assessed Value', 'Tax Rate/$1k', 'All-Funds Levy', 'NYS Tax Cap Limit', 'Cap Headroom'
])
style_header_row(ws3, 4, 10)
r = 5
for yr in range(2018, 2028):
    tb = townwide_budget[yr]
    tc = all_funds_taxcap.get(yr, {})
    ws3.cell(r, 1, f'{yr} Tent.' if yr == 2027 else (f'{yr}*' if yr == 2026 else str(yr)))
    ws3.cell(r, 2, tb['exp'])
    ws3.cell(r, 3, tb['rev'])
    ws3.cell(r, 4, tb['app_fb'])
    ws3.cell(r, 5, f'=B{r}-C{r}-D{r}')
    ws3.cell(r, 6, tb['av'])
    ws3.cell(r, 7, f'=E{r}/F{r}*1000')
    ws3.cell(r, 8, tc.get('tot_levy'))
    ws3.cell(r, 9, tc.get('cap_limit'))
    ws3.cell(r, 10, f'=I{r}-H{r}' if tc.get('cap_limit') else None)
    style_data_row(ws3, r, 10, FMT_CURR, is_bold=(yr in (2025, 2026, 2027)))
    ws3.cell(r, 7).number_format = FMT_RATE
    r += 1
ws3.cell(r + 1, 1, '*Note: In FY2026, $1,754,772 of Library funding was removed from the Town General Fund into a separate library tax levy. Before library removal, FY2026 All-Funds Levy was $30,939,035 (+2.48% YoY).').font = font_sub

# --- TAB 4: DEBT & LONG-TERM LIABILITIES ---
ws4 = setup_sheet(
    'Debt & OPEB Stress',
    'General Obligation Debt Maturity Schedule (as of 12/31/2025) & Long-Term Liabilities Stress Matrix',
    [26, 16, 16, 16, 15, 18]
)
ws4.append([])
ws4.append(['Maturity Period', 'Principal', 'Interest', 'Total Debt Service', '% of Principal', 'Cumulative %'])
style_header_row(ws4, 4, 6)
r = 5
start_r = r
for per, prin, intr in debt_sched:
    ws4.cell(r, 1, per)
    ws4.cell(r, 2, prin)
    ws4.cell(r, 3, intr)
    ws4.cell(r, 4, f'=B{r}+C{r}')
    ws4.cell(r, 5, f'=B{r}/$B$15')
    ws4.cell(r, 6, f'=SUM($B${start_r}:B{r})/$B$15')
    style_data_row(ws4, r, 6, FMT_CURR)
    ws4.cell(r, 5).number_format = FMT_PCT
    ws4.cell(r, 6).number_format = FMT_PCT
    r += 1
ws4.cell(r, 1, 'Total GO Bonds Payable')
ws4.cell(r, 2, f'=SUM(B{start_r}:B{r-1})')
ws4.cell(r, 3, f'=SUM(C{start_r}:C{r-1})')
ws4.cell(r, 4, f'=SUM(D{start_r}:D{r-1})')
ws4.cell(r, 5, 1.0)
ws4.cell(r, 6, 1.0)
style_data_row(ws4, r, 6, FMT_CURR, is_total=True)
ws4.cell(r, 5).number_format = FMT_PCT
ws4.cell(r, 6).number_format = FMT_PCT

r += 2
r = add_section(ws4, r, 'LONG-TERM OBLIGATIONS & SENSITIVITY STRESS TEST (AS OF 12/31/2025)', 6)
ws4.cell(r, 1, 'Scenario')
ws4.cell(r, 2, 'Debt + BAN + CompAbs')
ws4.cell(r, 3, 'Net Pension (ERS+PFRS)')
ws4.cell(r, 4, 'Total OPEB Liability')
ws4.cell(r, 5, 'Total LT Obligations')
ws4.cell(r, 6, 'Per Capita (18,468)')
style_header_row(ws4, r, 6)
r += 1
scenarios = [
    ('Base Case (Audited 12/31/2025)', base_debt, base_pen, base_opeb, None),
    ('Discount Rate -100 bps (Pen 4.9% / OPEB 3.43%)', base_debt, stress_pen_minus1, stress_opeb_minus1dr, fill_warn),
    ('Healthcare Trend +100 bps (8.0% -> 5.5%)', base_debt, base_pen, stress_opeb_plus1hc, fill_warn),
    ('Discount Rate +100 bps (Pen 6.9% / OPEB 5.43%)', base_debt, max(0, -2208720 + 609373), 71279608, fill_green),
]
for lbl, d, p_val, o_val, fl in scenarios:
    ws4.cell(r, 1, lbl)
    ws4.cell(r, 2, d)
    ws4.cell(r, 3, p_val)
    ws4.cell(r, 4, o_val)
    ws4.cell(r, 5, f'=SUM(B{r}:D{r})')
    ws4.cell(r, 6, f'=E{r}/{POP}')
    style_data_row(ws4, r, 6, FMT_CURR, is_bold=('Base' in lbl), fill=fl)
    r += 1

# --- TAB 5: SPECIAL DISTRICTS & OPEB HISTORY ---
ws5 = setup_sheet(
    'Special Districts & OPEB',
    'FY2025 Special Districts Financial Health & 8-Year OPEB Trend (2018–2025)',
    [30, 15, 15, 15, 15, 15, 14]
)
ws5.append([])
ws5.append(['Special District (FY2025 Audited)', 'Revenues', 'Expenditures', 'Net Transfers', 'Net Change', 'Ending FB', 'FB % of Exp'])
style_header_row(ws5, 4, 7)
sd_2025 = [
    ('Consolidated Water', 4132243, 2925846, -1393129, 2664734),
    ('Cedar Downs Water', 54942, 38399, -4116, 214208),
    ('The Farms Water', 96708, 86773, -21631, 141962),
    ('Old Post Road Water', 122157, 87900, -32840, 232878),
    ('Bedford Village Memorial Park', 1015316, 909272, -100673, 309515),
    ('Bedford Hills Memorial Park', 1094805, 913067, -119994, 311200),
    ('Katonah Memorial Park', 1028490, 902824, -94141, 1107690),
    ('Bedford Village Lighting (DEFICIT)', 20180, 18818, -4688, -6463),
    ('Bedford Hills Lighting', 39882, 22110, -11199, 49386),
    ('Katonah Lighting', 28504, 21558, -10157, 26209),
    ('Fire Protection District No. 1', 139716, 139716, 0, 51008),
    ('Bedford Ambulance District No. 1', 550483, 570621, 0, 40824),
    ('BHK Business Sewer (WATCH)', 818613, 939163, -58450, 54091),
    ('BHK Sewer Phase II', 54535, 6491, -14660, 48894),
]
r = 5
sd_start = r
for name, rev, exp, trf, end_fb in sd_2025:
    ws5.cell(r, 1, name)
    ws5.cell(r, 2, rev)
    ws5.cell(r, 3, exp)
    ws5.cell(r, 4, trf)
    ws5.cell(r, 5, f'=B{r}-C{r}+D{r}')
    ws5.cell(r, 6, end_fb)
    ws5.cell(r, 7, f'=F{r}/(C{r}-D{r})')
    fl = fill_warn if ('DEFICIT' in name or 'WATCH' in name) else None
    style_data_row(ws5, r, 7, FMT_CURR, fill=fl)
    ws5.cell(r, 7).number_format = FMT_PCT
    r += 1
ws5.cell(r, 1, 'Total Special Districts')
for c in range(2, 7):
    col_l = get_column_letter(c)
    ws5.cell(r, c, f'=SUM({col_l}{sd_start}:{col_l}{r-1})')
ws5.cell(r, 7, f'=F{r}/(C{r}-D{r})')
style_data_row(ws5, r, 7, FMT_CURR, is_total=True)
ws5.cell(r, 7).number_format = FMT_PCT

r += 2
r = add_section(ws5, r, '8-YEAR OPEB LIABILITY & PAY-GO BURDEN (GASB 75 RSI, 2018–2025)', 7)
ws5.cell(r, 1, 'Fiscal Year')
ws5.cell(r, 2, 'Total OPEB Liability')
ws5.cell(r, 3, 'Covered Payroll')
ws5.cell(r, 4, 'OPEB % of Payroll')
ws5.cell(r, 5, 'Discount Rate')
ws5.cell(r, 6, 'Annual Pay-Go Pmts')
ws5.cell(r, 7, 'Pay-Go % Payroll')
style_header_row(ws5, r, 7)
r += 1
for yr in range(2018, 2026):
    o = opeb_rsi[yr]
    ws5.cell(r, 1, str(yr))
    ws5.cell(r, 2, o['tol'])
    ws5.cell(r, 3, o['payroll'])
    ws5.cell(r, 4, f'=B{r}/C{r}')
    ws5.cell(r, 5, o['dr']/100)
    ws5.cell(r, 6, o['ben_pmts'])
    ws5.cell(r, 7, f'=F{r}/C{r}')
    style_data_row(ws5, r, 7, FMT_CURR)
    ws5.cell(r, 4).number_format = FMT_PCT
    ws5.cell(r, 5).number_format = '0.00%'
    ws5.cell(r, 7).number_format = FMT_PCT
    r += 1

out_xlsx = os.path.join(BASE, 'Bedford_NY_Muni_Finance_Analysis.xlsx')
wb.save(out_xlsx)
print(f'\nSaved Excel workbook: {out_xlsx}')
