// Verified Town of Bedford, NY Municipal Finance Dataset
// Sources: Town of Bedford Audited Financial Statements (FY2021-FY2025, PKF O'Connor Davies),
// Adopted Budgets (2018-2026), 2027 Preliminary Budget & Public Hearing Slides (Nov 17, 2026;
// Board adopted final 2027 budget Dec 1, 2026 - final adopted PDF pending on Town portal),
// S&P Global Ratings Report (Aug 24, 2023), and 2026 Town Assessor RAR / Level of Assessment (6.75%).

window.BEDFORD_DATA = {
  meta: {
    asOf: 'FY2025 Audited & FY2027 Preliminary Budget (Adopted Dec. 1, 2026; final PDF pending)',
    population: 18468,
    marketValue2023: 6427173000,
    equalizationRate2026: 0.0675, // 2026 NYS ORPTS / Bedford Assessor RAR & Level of Assessment (val. date July 1, 2025)
    equalizationRateDate: '2026 Assessor RAR (July 1, 2025 val. date)',
    spRating: 'AAA',
    spOutlook: 'Stable',
    spDate: 'Aug. 24, 2023 S&P report; management MD&A notes AAA/Stable & Moody’s top rating as of June 2026',
    auditor: "PKF O'Connor Davies, LLP",
    auditOpinion: 'Unmodified (Clean) — 5 Consecutive Years (FY2021–FY2025)',
    portalUrl: 'https://bedfordny.gov/169/Fiscal-and-Governance-Transparency',
    libraryCarveOut2026: 1754772,
    libraryVoterApproved2026: 2628845
  },

  // 10-Year Town-Wide & All-Funds Budget & Tax Cap History (2018–2027)
  // 2020-2024 All-Funds figures verified directly from high-res scans of each year's Adopted Budget Tax Cap Analysis page.
  // Note: In 2021, Town printed Excess/Reserve = $19,407 ($26,871,029 - $26,851,623 = $19,406 due to unrounded Excel cents).
  budgets: [
    { year: 2018, twExp: 29693208, twRev: 9082646,  twAppFB: 350000, twLevy: 20260562, av: 587836834, twRate: 34.4663, allApprop: null,     allLevy: null,     capLimit: null,     headroom: null },
    { year: 2019, twExp: 31191885, twRev: 9777546,  twAppFB: 350000, twLevy: 21064339, av: 590181207, twRate: 35.6913, allApprop: null,     allLevy: 25251132, capLimit: null,     headroom: null },
    { year: 2020, twExp: 32462619, twRev: 10506996, twAppFB: 200000, twLevy: 21755623, av: 591460491, twRate: 36.7829, allApprop: 40943398, allLevy: 25984733, capLimit: 25986311, headroom: 1578 },
    { year: 2021, twExp: 32159380, twRev: 9393282,  twAppFB: 0,      twLevy: 22766098, av: 592475504, twRate: 38.4254, allApprop: 40734451, allLevy: 26851623, capLimit: 26871029, headroom: 19407 },
    { year: 2022, twExp: 33706210, twRev: 9827523,  twAppFB: 350000, twLevy: 23528687, av: 594646894, twRate: 39.5675, allApprop: 42277260, allLevy: 27504235, capLimit: 27704543, headroom: 200308 },
    { year: 2023, twExp: 35434268, twRev: 10276267, twAppFB: 850000, twLevy: 24308001, av: 598479131, twRate: 40.6163, allApprop: 44175478, allLevy: 28285078, capLimit: 28302022, headroom: 16944 },
    { year: 2024, twExp: 37193065, twRev: 11176356, twAppFB: 700000, twLevy: 25316709, av: 601012902, twRate: 42.1234, allApprop: 46307005, allLevy: 29375569, capLimit: 29418811, headroom: 43242 },
    { year: 2025, twExp: 38391406, twRev: 11829145, twAppFB: 700000, twLevy: 25862261, av: 604849342, twRate: 42.7582, allApprop: 47534497, allLevy: 30189657, capLimit: 30452366, headroom: 262709 },
    { year: 2026, twExp: 38246652, twRev: 12949371, twAppFB: 600000, twLevy: 24697281, av: 606998137, twRate: 40.6876, allApprop: 47598369, allLevy: 29184263, capLimit: 31494500, headroom: 2310237, headroomWithLib: 555465, allLevyWithLib: 30939035 },
    { year: 2027, twExp: 39410095, twRev: 13540167, twAppFB: 600000, twLevy: 25269928, av: 606760516, twRate: 41.6473, allApprop: 49227533, allLevy: 29929755, capLimit: 30505517, headroom: 575762,  carryover: 471686, allLevyWithLib: 31684527, preliminary: true }
  ],

  // 5-Year Audited Governmental Funds & Liquidity (FY2021–FY2025)
  // Per GASB 68, ERS and PFRS net pension liabilities (assets) are stored separately and never netted.
  audited: [
    {
      year: 2021, gfRev: 25674725, gfExp: 21292571, gfChg: 3182521,
      gfUnassigned: 9937398, gfOtherFB: 2622791, gfTotalFB: 12560189,
      hwFB: 4629771, sdFB: 5256614, capFB: 7392119, otherFB: 883016, totFB: 30721709, nonCapFB: 23329590,
      totCash: 32728023, nonCapCash: 24002592, daysCash: 227,
      goBonds: 46921395, bans: 0, nplERS: 20913, nplPFRS: 2380458, opeb: 91930845,
      totNetPos: -7379645, unrestrictedNP: -73966516,
      dsTotal: 4396272, pensionPaid: 2662034, opebPaid: 2025389, fixedCostPct: 23.5,
      salesTax: 4144716, mortgageTax: 1870523, safetyInsp: 914497, invEarnGF: 6291, parkingGF: 594741, finesGF: 394382
    },
    {
      year: 2022, gfRev: 27146598, gfExp: 21658976, gfChg: 3464607,
      gfUnassigned: 12710409, gfOtherFB: 3314387, gfTotalFB: 16024796,
      hwFB: 6238440, sdFB: 5634887, capFB: 4244002, otherFB: 525457, totFB: 32667582, nonCapFB: 28423580,
      totCash: 36005857, nonCapCash: 29901053, daysCash: 267,
      goBonds: 42849999, bans: 0, nplERS: -1723203, nplPFRS: 719961, opeb: 71369426,
      totNetPos: 5515721, unrestrictedNP: -63769844,
      dsTotal: 5142436, pensionPaid: 2403173, opebPaid: 2293639, fixedCostPct: 24.1,
      salesTax: 4488192, mortgageTax: 1723608, safetyInsp: 1326987, invEarnGF: 136456, parkingGF: 730845, finesGF: 414643
    },
    {
      year: 2023, gfRev: 27440177, gfExp: 23281460, gfChg: 2332138,
      gfUnassigned: 14640137, gfOtherFB: 3716797, gfTotalFB: 18356934,
      hwFB: 7070772, sdFB: 5674837, capFB: 6339423, otherFB: 619312, totFB: 38061278, nonCapFB: 31721855,
      totCash: 42913914, nonCapCash: 33104224, daysCash: 291,
      goBonds: 45639998, bans: 0, nplERS: 4875774, nplPFRS: 7705392, opeb: 81342808,
      totNetPos: 6803297, unrestrictedNP: -64853344,
      dsTotal: 4666755, pensionPaid: 2426381, opebPaid: 2480250, fixedCostPct: 23.1,
      salesTax: 4498590, mortgageTax: 834065, safetyInsp: 1139750, invEarnGF: 772171, parkingGF: 823515, finesGF: 605672
    },
    {
      year: 2024, gfRev: 27762240, gfExp: 25098104, gfChg: -1078778,
      gfUnassigned: 14120154, gfOtherFB: 3158002, gfTotalFB: 17278156,
      hwFB: 7636498, sdFB: 5497798, capFB: 4651499, otherFB: 733984, totFB: 35797935, nonCapFB: 31146436,
      totCash: 39751438, nonCapCash: 32701393, daysCash: 261,
      goBonds: 41249997, bans: 1565000, nplERS: 3492712, nplPFRS: 6317335, opeb: 78010799,
      totNetPos: 26321401, unrestrictedNP: -60635108,
      dsTotal: 5501926, pensionPaid: 2812002, opebPaid: 2940682, fixedCostPct: 24.6,
      salesTax: 4644328, mortgageTax: 665276, safetyInsp: 1378563, invEarnGF: 1039541, parkingGF: 782387, finesGF: 651939
    },
    {
      year: 2025, gfRev: 30691552, gfExp: 26228848, gfChg: 1222361,
      gfUnassigned: 15537071, gfOtherFB: 2963446, gfTotalFB: 18500517,
      hwFB: 8125757, sdFB: 5246136, capFB: 6235925, otherFB: 1394360, totFB: 39502695, nonCapFB: 33266770,
      totCash: 41719405, nonCapCash: 34795056, daysCash: 272,
      goBonds: 43015296, bans: 1252000, nplERS: 3797686, nplPFRS: 7164225, opeb: 80947556,
      totNetPos: 35677617, unrestrictedNP: -56390504,
      dsTotal: 5025339, banPrinPaid: 313000, pensionPaid: 3334081, opebPaid: 2970399, fixedCostPct: 24.2,
      salesTax: 4851581, mortgageTax: 1125012, safetyInsp: 1381875, invEarnGF: 680667, parkingGF: 903389, finesGF: 729791
    }
  ],

  // 2027 Preliminary Fund Cost Structures (Nov. 17, 2026 Public Hearing Slides 15 & 17; exact Town labels)
  spending2027: {
    general: {
      total: 28914425,
      items: [
        { label: 'Personal Services', amount: 12566921, color: '#142A4A' },
        { label: 'Employee Benefits', amount: 10422666, color: '#2B5B84' },
        { label: 'Matls/Supplies/Utilities', amount: 2219790, color: '#235B42' },
        { label: 'Contractual Services', amount: 1889140, color: '#B47B2B' },
        { label: 'Debt Service', amount: 1805808, color: '#64748B' },
        { label: 'Equipment', amount: 10100, color: '#CBD5E1' }
      ]
    },
    highway: {
      total: 10000181,
      items: [
        { label: 'Matls/Supplies/Utilities', amount: 3344444, color: '#235B42' },
        { label: 'Personal Services', amount: 3001917, color: '#142A4A' },
        { label: 'Employee Benefits', amount: 2188486, color: '#2B5B84' },
        { label: 'Debt Service', amount: 1369134, color: '#64748B' },
        { label: 'Contractual Services', amount: 87500, color: '#B47B2B' },
        { label: 'Equipment', amount: 8700, color: '#CBD5E1' }
      ]
    }
  },

  // FY2025 Audited Government-Wide Functional Expenses (Statement of Activities, $42.06M)
  functionalExpenses2025: [
    { label: 'Public Safety (Police & Safety Insp.)', amount: 14064300, share: 33.4, color: '#142A4A' },
    { label: 'Transportation (Highway & Roads)', amount: 8639343, share: 20.5, color: '#235B42' },
    { label: 'Culture & Recreation (Parks, Rec & Lib.)', amount: 6660928, share: 15.8, color: '#2B5B84' },
    { label: 'General Government Support', amount: 6330432, share: 15.1, color: '#B47B2B' },
    { label: 'Home & Community Services (Water/Sewer/Plan.)', amount: 4593311, share: 10.9, color: '#4A7C59' },
    { label: 'Interest on Debt', amount: 990167, share: 2.4, color: '#64748B' },
    { label: 'Health & Other (Paramedics/Veterans)', amount: 780838, share: 1.9, color: '#94A3B8' }
  ],

  // FY2025 General Fund Revenue Sources ($30.69M, incl. $1.18M ARPA capital pass-through)
  gfRevenues2025: [
    { label: 'Real Property Taxes', amount: 17198764, color: '#142A4A' },
    { label: 'Sales Tax & Franchise', amount: 5181338, color: '#235B42' },
    { label: 'Dept. Fees (Insp., Parking, Rec)', amount: 3197591, color: '#2B5B84' },
    { label: 'State Aid & Mortgage Tax', amount: 1259284, color: '#B47B2B' },
    { label: 'Federal Aid (ARPA)', amount: 1176800, color: '#64748B' },
    { label: 'Interest & Rentals', amount: 874298, color: '#4A7C59' },
    { label: 'PILOTs & Tax Penalties', amount: 837915, color: '#8C6D46' },
    { label: 'Fines, Licenses & Misc.', amount: 965562, color: '#94A3B8' }
  ],

  // Existing GO Bond Debt Maturity Schedule as of 12/31/2025 ($43,015,296 principal + $8,209,513 interest)
  // Excludes future borrowing (Bedford has issued capital bonds biennially in 2021, 2023, and 2025).
  debtSchedule: [
    { period: '2026', principal: 4275297, interest: 1114394 },
    { period: '2027', principal: 4089997, interest: 1021095 },
    { period: '2028', principal: 4139999, interest: 921605 },
    { period: '2029', principal: 3885000, interest: 825172 },
    { period: '2030', principal: 3934998, interest: 736479 },
    { period: '2031–35 (avg/yr)', principal: 2575001, interest: 487439, totalPrin: 12875005, totalInt: 2437196, years: 5 },
    { period: '2036–40 (avg/yr)', principal: 1292000, interest: 180461, totalPrin: 6460000,  totalInt: 902306,  years: 5 },
    { period: '2041–45 (avg/yr)', principal: 560000,  interest: 45549,  totalPrin: 2800000,  totalInt: 227744,  years: 5 },
    { period: '2046–51 (avg/yr)', principal: 92500,   interest: 3920,   totalPrin: 555000,   totalInt: 23522,   years: 6 }
  ],

  // NYSHIP Health Insurance Premiums (2020–2026, from Nov. 17, 2026 Budget Hearing Slide 9)
  nyship: [
    { year: 2020, single: 12382, family: 28651 },
    { year: 2021, single: 12898, family: 29427 },
    { year: 2022, single: 14353, family: 33165 },
    { year: 2023, single: 16141, family: 38110 },
    { year: 2024, single: 17348, family: 40405 },
    { year: 2025, single: 17754, family: 40414 },
    { year: 2026, single: 19338, family: 43965 }
  ],

  // NYS Retirement System Employer Contribution Rates (2020–2026 actual; 2027–2028 projected, Slide 11)
  pensionRates: [
    { year: 2020, ers: 14.6, pfrs: 23.5 },
    { year: 2021, ers: 14.6, pfrs: 24.4 },
    { year: 2022, ers: 16.2, pfrs: 28.3 },
    { year: 2023, ers: 11.6, pfrs: 27.0 },
    { year: 2024, ers: 13.1, pfrs: 27.8 },
    { year: 2025, ers: 15.2, pfrs: 31.2 },
    { year: 2026, ers: 16.5, pfrs: 33.7 },
    { year: 2027, ers: 17.6, pfrs: 36.5, projected: true },
    { year: 2028, ers: 17.3, pfrs: 37.4, projected: true }
  ],

  // Debt & Long-Term Obligations Stress Scenarios (as of 12/31/2025)
  // Audited Long-Term Liabilities (Note 3E) = $138,301,328; plus $1,252,000 short-term Land Purchase BAN (Note 3D; renewed to $1,102,000 at 3.50% in Jan. 2026 per Note 6) = $139,553,328.
  ltScenarios: {
    base: {
      label: 'Audited Base Case (12/31/2025)',
      note: 'Audited LT Liabilities ($138.30M) + $1.25M short-term BAN (renewed to $1.102M at 3.50% in Jan. 2026). Pension uses a 5.90% expected investment return; OPEB uses a 4.43% 20-yr municipal bond index yield (7.0% → 4.5% healthcare trend).',
      debtOther: 47643861,
      pension: 10961911,
      opeb: 80947556
    },
    rateDown: {
      label: 'Discount / Return Rate -1.0%',
      note: 'Pension expected investment return cut to 4.90% ($26.10M combined NPL); OPEB municipal bond yield cut to 3.43% ($92.90M).',
      debtOther: 47643861,
      pension: 26097053,
      opeb: 92903152
    },
    hcUp: {
      label: 'Higher Medical Inflation (+1.0%)',
      note: 'Healthcare cost trend rises to 8.0% → 5.5% ultimate, adding $12.52M to Total OPEB Liability ($93.47M).',
      debtOther: 47643861,
      pension: 10961911,
      opeb: 93466088
    },
    rateUp: {
      label: 'Discount / Return Rate +1.0%',
      note: 'At 6.90% pension return, ERS shifts to a -$2.21M net pension asset while PFRS remains a +$609k liability (GASB 68 does not net separate plans); OPEB drops to $71.28M at 5.43% bond yield.',
      debtOther: 47643861,
      pension: 609373,
      opeb: 71279608
    }
  },

  // Tax Calculator Rates (per $1,000 Assessed Value)
  // Town-Wide 2026 rates are from 2026 Adopted Budget book; 2027 rates & Bedford Hills non-Town estimates are from Nov. 17, 2026 Public Hearing Slide 12.
  taxRates: {
    townWide: {
      general:    { label: 'General Fund (Police, Admin, Rec)', r2026: 25.3898, r2027: 26.1069 },
      highway:    { label: 'Highway Fund (Roads & Snow)',       r2026: 14.5000, r2027: 14.7237 },
      openSpace:  { label: 'Open Space Preservation',           r2026: 0.7978,  r2027: 0.8166 },
      paramedics: { label: 'Paramedic / Ambulance District 1',  r2026: 0.9700,  r2027: 1.0300 }
    },
    water: {
      consolidated: { label: 'Consolidated Water District', r2026: 5.8200, r2027: 6.0800 }
    },
    hamlets: {
      bedford_hills: {
        name: 'Bedford Hills',
        parkLabel: 'Bedford Hills Memorial Park',
        park2026: 4.94, park2027: 5.19, parkExact: true,
        fireLabel: 'Bedford Hills Fire District (Town est.)',
        fire2026: 14.02, fire2027: 14.31,
        school2026: 173.30, school2027: 176.76,
        county2026: 29.66, county2027: 30.26,
        library2026: 4.34, library2027: 4.33
      },
      bedford_village: {
        name: 'Bedford Village',
        parkLabel: 'Bedford Village Memorial Park',
        park2026: null, park2027: null, parkExact: false,
        fireLabel: null, fire2026: null, fire2027: null,
        school2026: null, school2027: null,
        county2026: 29.66, county2027: 30.26,
        library2026: null, library2027: null
      },
      katonah: {
        name: 'Katonah',
        parkLabel: 'Katonah Memorial Park',
        park2026: null, park2027: null, parkExact: false,
        fireLabel: null, fire2026: null, fire2027: null,
        school2026: null, school2027: null,
        county2026: 29.66, county2027: 30.26,
        library2026: null, library2027: null
      }
    }
  },

  // All 14 Special Districts (FY2025 Audited + FY2027 Preliminary Tax Levy)
  // Includes exact Nonspendable/Restricted vs. Assigned split from FY2025 Audited Combining Balance Sheet (pp. 75-76)
  // and FY2025 Net Change (pp. 77-78).
  // Status criteria (published transparently):
  //   "Strong Available FB": Assigned FB >= 25% of annual outlays (exp + transfers)
  //   "Modest Available FB": Assigned FB >= 5% and < 25% of annual outlays
  //   "Tight Available FB":  Assigned FB >= 0% and < 5% of annual outlays (or steep drawdown >50%)
  //   "Fund Deficit":        Negative ending fund balance
  specialDistricts: [
    { name: 'Consolidated Water',           cat: 'Water',     rev25: 4132243, exp25: 2925846, trf25: -1393129, chg25: -186732, fb25: 2664734, restricted25: 74542,  assigned25: 2558048, levy27: 817640,  status: 'Strong Available FB', note: 'User-fee funded ($3.21M fees + $779k levy). Planned -$187k drawdown in FY2025; Assigned FB = 59% of outlays.' },
    { name: 'Cedar Downs Water',            cat: 'Water',     rev25: 54942,   exp25: 38399,   trf25: -4116,    chg25: 12427,   fb25: 214208,  restricted25: 0,      assigned25: 213878,  levy27: 20109,   status: 'Strong Available FB', note: '0% levy change in 2027; +$12k surplus in FY2025; Assigned FB > 5x annual outlays.' },
    { name: 'The Farms Water',              cat: 'Water',     rev25: 96708,   exp25: 86773,   trf25: -21631,   chg25: -11696,  fb25: 141962,  restricted25: 13810,  assigned25: 126832,  levy27: 53948,   status: 'Strong Available FB', note: '-$12k drawdown in FY2025; +0.98% levy in 2027; Assigned FB = 117% of outlays.' },
    { name: 'Old Post Road Water',          cat: 'Water',     rev25: 122157,  exp25: 87900,   trf25: -32840,   chg25: 1417,    fb25: 232878,  restricted25: 25354,  assigned25: 207194,  levy27: 45593,   status: 'Strong Available FB', note: '0% levy change in 2027; Assigned FB = 172% of outlays (exp + debt transfers).' },
    { name: 'Katonah Memorial Park',        cat: 'Parks',     rev25: 1028490, exp25: 902824,  trf25: -94141,   chg25: 31525,   fb25: 1107690, restricted25: 0,      assigned25: 1089963, levy27: 873854,  status: 'Strong Available FB', note: '+$32k surplus in FY2025; Assigned FB = 109% of annual outlays.' },
    { name: 'Bedford Village Memorial Park',cat: 'Parks',     rev25: 1015316, exp25: 909272,  trf25: -100673,  chg25: 5371,    fb25: 309515,  restricted25: 0,      assigned25: 291788,  levy27: 945175,  status: 'Strong Available FB', note: '+$5.4k surplus in FY2025; Assigned FB = 29% of outlays ($0 restricted).' },
    { name: 'Bedford Hills Memorial Park',  cat: 'Parks',     rev25: 1094805, exp25: 913067,  trf25: -119994,  chg25: 61744,   fb25: 311200,  restricted25: 247616, assigned25: 45857,   levy27: 1008396, status: 'Tight Available FB',  note: '+$62k surplus in FY2025, but 80% ($248k) of total FB is Restricted for debt service; Assigned FB is $45,857 (4.4% of outlays).' },
    { name: 'BHK Business Sewer District',  cat: 'Sewer',     rev25: 818613,  exp25: 939163,  trf25: -58450,   chg25: -179000, fb25: 54091,   restricted25: 0,      assigned25: 50152,   levy27: 0,       status: 'Tight Available FB',  note: 'User-fee funded ($0 levy). Operating gap -$121k plus -$58k debt transfer = -$179k net (-77% FB drop from $233k; FY2023 was $47k); cash $3,822 vs. $144k AP.' },
    { name: 'BHK Sewer Phase II',           cat: 'Sewer',     rev25: 54535,   exp25: 6491,    trf25: -14660,   chg25: 33384,   fb25: 48894,   restricted25: 0,      assigned25: 48894,   levy27: 0,       status: 'Strong Available FB', note: 'User-fee funded expansion; +$33k surplus in FY2025; Assigned FB = 231% of outlays.' },
    { name: 'Bedford Hills Lighting',       cat: 'Lighting',  rev25: 39882,   exp25: 22110,   trf25: -11199,   chg25: 6573,    fb25: 49386,   restricted25: 0,      assigned25: 49386,   levy27: 39599,   status: 'Strong Available FB', note: '+$6.6k surplus in FY2025; Assigned FB = 148% of outlays.' },
    { name: 'Katonah Lighting',             cat: 'Lighting',  rev25: 28504,   exp25: 21558,   trf25: -10157,   chg25: -3211,   fb25: 26209,   restricted25: 0,      assigned25: 26209,   levy27: 29900,   status: 'Strong Available FB', note: '-$3.2k drawdown in FY2025; 0% levy change in 2027; Assigned FB = 83% of outlays.' },
    { name: 'Bedford Village Lighting',     cat: 'Lighting',  rev25: 20180,   exp25: 18818,   trf25: -4688,    chg25: -3326,   fb25: -6463,   restricted25: 0,      assigned25: -6463,   levy27: 26003,   status: 'Fund Deficit',        note: '-$6,463 year-end deficit (-$4,125 pooled cash); Town increased levy in 2025–2026 to restore positive balance.' },
    { name: 'Fire Protection District #1',  cat: 'Emergency', rev25: 139716,  exp25: 139716,  trf25: 0,        chg25: 0,       fb25: 51008,   restricted25: 0,      assigned25: 51008,   levy27: 170532,  status: 'Strong Available FB', note: 'Pass-through fire contract coverage; Assigned FB = 37% of annual outlays.' },
    { name: 'Bedford Ambulance / Paramedic',cat: 'Emergency', rev25: 550483,  exp25: 570621,  trf25: 0,        chg25: -20138,  fb25: 40824,   restricted25: 0,      assigned25: 40824,   levy27: 629078,  status: 'Modest Available FB', note: '-$20k drawdown in FY2025; Assigned FB = 7.2% of outlays. Levy rose +35% over 3 yrs ($464k in 2024 → $629k in 2027).' }
  ],

  // Official Source Documents Catalog (17 filings including 2020-2024 Adopted Budgets)
  sources: [
    { category: 'Audited Financial Statements', title: 'FY2025 Audited Financial Statements (PKF O’Connor Davies)', url: 'https://bedfordny.gov/DocumentCenter/View/5070/Final-2025-TOB-Audited-Financial-Statements' },
    { category: 'Audited Financial Statements', title: 'FY2024 Audited Financial Statements', url: 'https://bedfordny.gov/DocumentCenter/View/3952/Final-2024-TOB-Audited-Financial-Statements' },
    { category: 'Audited Financial Statements', title: 'FY2023 Audited Financial Statements', url: 'https://bedfordny.gov/DocumentCenter/View/1943/Final-2023-Town-of-Bedford-FS' },
    { category: 'Audited Financial Statements', title: 'FY2022 Audited Financial Statements & Single Audit', url: 'https://bedfordny.gov/DocumentCenter/View/1942/2022-Town-of-Bedford---Audited-Financial-Statements-' },
    { category: 'Audited Financial Statements', title: 'FY2021 Audited Financial Statements', url: 'https://bedfordny.gov/DocumentCenter/View/1941/2021-Town-of-Bedford-FS---Final' },
    { category: 'Budgets & Presentations', title: '2027 Tentative Town Budget', url: 'https://bedfordny.gov/DocumentCenter/View/5403/2027-TENTATIVE-BUDGET' },
    { category: 'Budgets & Presentations', title: '2027 Preliminary Budget Public Hearing Slides (Nov 17, 2026)', url: 'https://bedfordny.gov/DocumentCenter/View/5445/2027-BUDGET-POWER-POINT-002' },
    { category: 'Budgets & Presentations', title: '2026 Adopted Town Budget (incl. Library Levy Schedule)', url: 'https://bedfordny.gov/DocumentCenter/View/4478/2026-Adopted-Budget-PDF' },
    { category: 'Budgets & Presentations', title: '2025 Adopted Town Budget', url: 'https://bedfordny.gov/DocumentCenter/View/3120/2025-Adopted-Budget-PDF' },
    { category: 'Budgets & Presentations', title: '2024 Adopted Town Budget', url: 'https://bedfordny.gov/DocumentCenter/View/1456/2024-Adopted-Budget-PDF' },
    { category: 'Budgets & Presentations', title: '2023 Adopted Town Budget', url: 'https://bedfordny.gov/DocumentCenter/View/153/2023-Adopted-Town-Budget-PDF' },
    { category: 'Budgets & Presentations', title: '2022 Adopted Town Budget', url: 'https://bedfordny.gov/DocumentCenter/View/1142/2022-Adopted-Town-Budget---Final' },
    { category: 'Budgets & Presentations', title: '2021 Adopted Town Budget', url: 'https://bedfordny.gov/DocumentCenter/View/1140/2021-Adopted-Town-Budget---Final' },
    { category: 'Budgets & Presentations', title: '2020 Adopted Town Budget', url: 'https://bedfordny.gov/DocumentCenter/View/1141/2020-Adopted-Town-Budget---Final' },
    { category: 'Credit & Long-Term Planning', title: 'S&P Global Ratings — Bedford AAA/Stable Credit Summary (2023)', url: 'https://bedfordny.gov/DocumentCenter/View/1149/Standard-and-Poors-Triple-AAA-Rating---Bedford-2023-PDF' },
    { category: 'Credit & Long-Term Planning', title: 'Five-Year Financial Projections (2024–2028)', url: 'https://bedfordny.gov/DocumentCenter/View/158/Major-Fund-Summary-2024-to-2028-PDF' },
    { category: 'Governance & Sustainability', title: '2025 Sustainability & Climate Action Annual Report', url: 'https://bedfordny.gov/DocumentCenter/View/4477/2025-Annual-Report---Sustainability-and-Climate-Action' }
  ]
};
