/* Town of Bedford, NY — Interactive Charts, Tax Calculator & Explorers */

(function () {
  'use strict';

  const D = window.BEDFORD_DATA;
  if (!D) return;

  // Formatters
  const fmtCurr = (n) => {
    if (n === null || n === undefined || Number.isNaN(n)) return '—';
    const sign = n < 0 ? '-' : '';
    return sign + '$' + Math.round(Math.abs(n)).toLocaleString('en-US');
  };
  const fmtCurrSigned = (n) => {
    const sign = n > 0 ? '+' : (n < 0 ? '-' : '');
    return sign + '$' + Math.round(Math.abs(n)).toLocaleString('en-US');
  };
  const fmtM = (n) => '$' + (n / 1e6).toFixed(2) + 'M';
  const fmtPct = (n, d = 1) => n.toFixed(d) + '%';

  // Palette
  const C = {
    navy: '#142A4A',
    navyMid: '#2B5B84',
    forest: '#235B42',
    sage: '#4A7C59',
    amber: '#B47B2B',
    rose: '#9E3B33',
    slate: '#64748B',
    slateLight: '#94A3B8',
    grid: '#E6E3DB'
  };

  if (window.Chart) {
    Chart.defaults.font.family = "'Inter', -apple-system, BlinkMacSystemFont, sans-serif";
    Chart.defaults.color = '#4E5B6B';
    Chart.defaults.plugins.tooltip.backgroundColor = '#142A4A';
    Chart.defaults.plugins.tooltip.padding = 10;
    Chart.defaults.plugins.tooltip.cornerRadius = 8;
  }

  // =========================================================================
  // 1. INTERACTIVE TAX BILL ESTIMATOR
  // =========================================================================
  let inputMode = 'av'; // 'av' or 'mv'
  const EQ_RATE = D.meta.equalizationRate2026; // 0.0675 (2026 Assessor RAR)

  const valInput = document.getElementById('val-input');
  const valSlider = document.getElementById('val-slider');
  const valLabel = document.getElementById('val-input-label');
  const valHint = document.getElementById('val-equiv-hint');
  const hamletSel = document.getElementById('hamlet-select');
  const chkWater = document.getElementById('chk-water');
  const chkPark = document.getElementById('chk-park');
  const btnModeAV = document.getElementById('mode-av');
  const btnModeMV = document.getElementById('mode-mv');

  function getAssessedValue() {
    const raw = parseFloat(valInput.value) || 0;
    return inputMode === 'av' ? raw : raw * EQ_RATE;
  }

  function updateCalculator() {
    const av = Math.max(0, getAssessedValue());
    const mv = av / EQ_RATE;
    valHint.textContent = inputMode === 'av'
      ? `≈ ${fmtCurr(Math.round(mv / 5000) * 5000)} Market Value (at 6.75% RAR)`
      : `≈ ${fmtCurr(Math.round(av))} Assessed Value (at 6.75% RAR)`;

    const h = D.taxRates.hamlets[hamletSel.value];
    const tw = D.taxRates.townWide;
    const rows = [
      { label: tw.general.label,    r26: tw.general.r2026,    r27: tw.general.r2027 },
      { label: tw.highway.label,    r26: tw.highway.r2026,    r27: tw.highway.r2027 },
      { label: tw.openSpace.label,  r26: tw.openSpace.r2026,  r27: tw.openSpace.r2027 },
      { label: tw.paramedics.label, r26: tw.paramedics.r2026, r27: tw.paramedics.r2027 }
    ];
    if (chkPark.checked && h.park2026 !== null && h.park2027 !== null) {
      rows.push({ label: h.parkLabel, r26: h.park2026, r27: h.park2027 });
    }
    if (chkWater.checked) {
      rows.push({
        label: D.taxRates.water.consolidated.label,
        r26: D.taxRates.water.consolidated.r2026,
        r27: D.taxRates.water.consolidated.r2027
      });
    }

    let town26 = 0, town27 = 0;
    const tbody = document.getElementById('calc-table-body');
    tbody.innerHTML = '';

    rows.forEach((item) => {
      const b26 = (av / 1000) * item.r26;
      const b27 = (av / 1000) * item.r27;
      town26 += b26;
      town27 += b27;
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td>${item.label}</td>
        <td class="r">${fmtCurr(b26)}</td>
        <td class="r">${fmtCurr(b27)}</td>
        <td class="r">${fmtCurrSigned(b27 - b26)}</td>
      `;
      tbody.appendChild(tr);
    });

    if (!h.parkExact) {
      const trParkNote = document.createElement('tr');
      trParkNote.innerHTML = `
        <td style="color:#4E5B6B;font-style:italic;">${h.parkLabel}</td>
        <td class="r" colspan="3" style="color:#4E5B6B;font-style:italic;">Separate hamlet roll rate (2027 levy ${h.name === 'Bedford Village' ? '+3.83%' : '+3.80%'})</td>
      `;
      tbody.appendChild(trParkNote);
    }

    const trTot = document.createElement('tr');
    trTot.className = 'row-total';
    trTot.innerHTML = `
      <td>${h.parkExact ? 'Subtotal: Town of Bedford' : 'Subtotal: Town-Wide' + (chkWater.checked ? ' + Water' : '') + ' (excl. Hamlet Park)'}</td>
      <td class="r">${fmtCurr(town26)}</td>
      <td class="r">${fmtCurr(town27)}</td>
      <td class="r">${fmtCurrSigned(town27 - town26)}</td>
    `;
    tbody.appendChild(trTot);

    const diff = town27 - town26;
    const diffPct = town26 > 0 ? (diff / town26) * 100 : 0;

    document.getElementById('lbl-town-2027').textContent = h.parkExact ? '2027 Prelim. Town Tax' : '2027 Town-Wide (+ Water)';
    document.getElementById('out-town-2027').textContent = fmtCurr(town27);
    document.getElementById('out-town-chg').textContent = fmtCurrSigned(diff);
    document.getElementById('out-town-monthly').textContent =
      `${diff >= 0 ? '+' : '-'}$${(Math.abs(diff) / 12).toFixed(2)} / mo (${diffPct >= 0 ? '+' : ''}${diffPct.toFixed(1)}%)` +
      (h.parkExact && Math.round(av) === 72165 && chkWater.checked && chkPark.checked ? ' · Slide 12: +$105' : '');

    const bar = document.getElementById('tax-share-bar');
    const leg = document.getElementById('tax-share-legend');
    const shareTitle = document.getElementById('tax-share-title');

    if (h.parkExact && h.school2027 !== null && h.fire2027 !== null && h.library2027 !== null) {
      const school27 = (av / 1000) * h.school2027;
      const countyFire27 = (av / 1000) * (h.county2027 + h.fire2027);
      const lib27 = (av / 1000) * h.library2027;
      const total27 = school27 + countyFire27 + town27 + lib27;

      const townPct = total27 > 0 ? (town27 / total27) * 100 : 0;
      const schoolPct = total27 > 0 ? (school27 / total27) * 100 : 0;
      const cfPct = total27 > 0 ? (countyFire27 / total27) * 100 : 0;
      const libPct = total27 > 0 ? (lib27 / total27) * 100 : 0;

      document.getElementById('out-town-share').textContent = `${fmtPct(townPct)} of Bedford Hills benchmark`;
      document.getElementById('lbl-total-2027').textContent = 'Est. Total All-Taxes';
      document.getElementById('out-total-2027').textContent = fmtCurr(total27);
      document.getElementById('out-total-note').textContent = 'Bedford Hills / BCSD Town estimate';

      shareTitle.textContent = 'Illustrative Total Property Tax Split (2027 Prelim. · Bedford Hills / BCSD Town Estimate)';
      const segs = [
        { label: 'School',       pct: schoolPct, amt: school27,     color: '#2B5B84' },
        { label: 'Town',         pct: townPct,   amt: town27,       color: '#142A4A' },
        { label: 'County/Fire',  pct: cfPct,     amt: countyFire27, color: '#B47B2B' },
        { label: 'Library',      pct: libPct,    amt: lib27,        color: '#235B42' }
      ];
      bar.style.display = 'flex';
      bar.innerHTML = segs.map((s) =>
        `<div class="share-seg" style="width:${s.pct.toFixed(2)}%;background:${s.color};" title="${s.label}: ${fmtCurr(s.amt)} (${s.pct.toFixed(1)}%)">${s.pct >= 11 ? `${s.label} ${Math.round(s.pct)}%` : ''}</div>`
      ).join('');
      leg.innerHTML = segs.map((s) =>
        `<span><span class="legend-swatch" style="background:${s.color};"></span>${s.label}: <strong>${fmtCurr(s.amt)}</strong> (${s.pct.toFixed(1)}%)</span>`
      ).join('');
    } else {
      // Suppress non-Town total & share bar for Bedford Village & Katonah (school/fire/park rates not published in Town summary)
      document.getElementById('out-town-share').textContent = 'Excludes hamlet park & lighting';
      document.getElementById('lbl-total-2027').textContent = 'All-Taxes Total';
      document.getElementById('out-total-2027').textContent = 'N/A';
      document.getElementById('out-total-note').textContent = 'School/fire/park rates vary by district';
      shareTitle.textContent = `Full-Bill Breakdown Not Shown for ${h.name} (Hamlet Park, Fire & School Rates Vary)`;
      bar.style.display = 'none';
      leg.innerHTML = `<span style="color:#4E5B6B;">Select <strong>Bedford Hills</strong> to view the Town’s published full-bill example (School / County / Fire / Library). Katonah and Bedford Village span distinct park, fire, and school districts (including Katonah-Lewisboro UFSD and Bedford Central SD).</span>`;
    }

    const noteEl = document.getElementById('calc-note');
    if (h.parkExact) {
      noteEl.innerHTML = `<strong>Rate Sources &amp; Scope:</strong> Town-Wide 2026 rates are from the 2026 Adopted Budget book; 2027 Town rates and Bedford Hills non-Town estimates (School, County, Fire, Library) are from the Town’s Nov. 17, 2026 Public Hearing Slide 12 (which prints a $3,788 &rarr; $3,893 / +$105.27 Town change using slightly rounded 2026 billed rates vs. +$110 using budget-book rates). Lighting districts, smaller water districts, and STAR exemptions are excluded.`;
    } else {
      noteEl.innerHTML = `<strong>Rate Note for ${h.name}:</strong> Table shows exact Town-Wide and Consolidated Water rates only. ${h.parkLabel}, Fire District, School District (Bedford Central, Katonah-Lewisboro, or Byram Hills), and Lighting rates are omitted because parcel-level rates are not published in the Town summary. Always consult your official tax bill or the Town Receiver of Taxes; STAR exemptions are not deducted.`;
    }
  }

  btnModeAV.addEventListener('click', () => {
    if (inputMode === 'av') return;
    const av = Math.round(getAssessedValue() / 500) * 500;
    inputMode = 'av';
    btnModeAV.classList.add('active');
    btnModeMV.classList.remove('active');
    valLabel.textContent = 'Taxable Assessed Value ($)';
    valInput.min = 10000; valInput.max = 500000; valInput.step = 500;
    valSlider.min = 25000; valSlider.max = 250000; valSlider.step = 500;
    valInput.value = av;
    valSlider.value = Math.min(250000, Math.max(25000, av));
    updateCalculator();
  });

  btnModeMV.addEventListener('click', () => {
    if (inputMode === 'mv') return;
    const mv = Math.round((getAssessedValue() / EQ_RATE) / 25000) * 25000;
    inputMode = 'mv';
    btnModeMV.classList.add('active');
    btnModeAV.classList.remove('active');
    valLabel.textContent = 'Approx. Market Value ($)';
    valInput.min = 200000; valInput.max = 5000000; valInput.step = 25000;
    valSlider.min = 300000; valSlider.max = 3000000; valSlider.step = 25000;
    valInput.value = mv;
    valSlider.value = Math.min(3000000, Math.max(300000, mv));
    updateCalculator();
  });

  valInput.addEventListener('input', () => {
    valSlider.value = valInput.value;
    updateCalculator();
  });
  valSlider.addEventListener('input', () => {
    valInput.value = valSlider.value;
    updateCalculator();
  });
  [hamletSel, chkWater, chkPark].forEach((el) => el.addEventListener('change', updateCalculator));
  updateCalculator();

  // =========================================================================
  // 2. BUDGET & TAX CAP CHART + TABLE
  // =========================================================================
  const budgetRows = D.budgets.filter((b) => b.year >= 2019);
  const btBody = document.getElementById('budget-table-body');
  D.budgets.forEach((b) => {
    const tr = document.createElement('tr');
    const yrLbl = b.preliminary ? `${b.year} Prelim.*` : (b.year === 2026 ? '2026*' : `${b.year}`);
    let hrCell = '—';
    if (b.headroom !== null) {
      if (b.year === 2026 && b.headroomWithLib) {
        hrCell = `<span class="badge badge-green">${fmtCurr(b.headroom)}</span><div style="font-size:0.72rem;color:#4E5B6B;">(${fmtCurr(b.headroomWithLib)} pre-lib.)</div>`;
      } else if (b.year === 2027 && b.carryover) {
        hrCell = `<span class="badge badge-green">${fmtCurr(b.headroom)}</span><div style="font-size:0.72rem;color:#4E5B6B;">(incl. ${fmtCurr(b.carryover)} carry.)</div>`;
      } else {
        hrCell = `<span class="badge badge-green">${fmtCurr(b.headroom)}</span>`;
      }
    }
    tr.innerHTML = `
      <td><strong>${yrLbl}</strong></td>
      <td class="r">${fmtCurr(b.twExp)}</td>
      <td class="r">${fmtCurr(b.allApprop)}</td>
      <td class="r">${fmtCurr(b.allLevy)}</td>
      <td class="r">${fmtCurr(b.capLimit)}</td>
      <td class="r">${hrCell}</td>
      <td class="r">$${b.twRate.toFixed(4)}</td>
    `;
    btBody.appendChild(tr);
  });

  let taxCapChart = null;
  function renderTaxCapChart(mode) {
    if (!window.Chart) return;
    const labels = budgetRows.map((b) => (b.preliminary ? '2027 Prelim.' : String(b.year)));
    const levyData = budgetRows.map((b) =>
      mode === 'adjusted' && b.allLevyWithLib ? b.allLevyWithLib / 1e6 : b.allLevy / 1e6
    );
    // In constant-library-baseline mode, hide the ex-library 2026-2027 statutory cap so bases are never mixed
    const capData = budgetRows.map((b) => {
      if (!b.capLimit) return null;
      if (mode === 'adjusted' && b.year >= 2026) return null;
      return b.capLimit / 1e6;
    });

    const ctx = document.getElementById('chart-taxcap').getContext('2d');
    if (taxCapChart) taxCapChart.destroy();
    taxCapChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels,
        datasets: [
          {
            type: 'bar',
            label: mode === 'adjusted'
              ? 'Town Levy + Constant $1.75M Former Library Baseline'
              : 'Official Town All-Funds Tax Levy',
            data: levyData,
            backgroundColor: budgetRows.map((b) => (b.year >= 2026 ? C.forest : C.navy)),
            borderRadius: 6,
            barPercentage: 0.62
          },
          {
            type: 'line',
            label: mode === 'adjusted'
              ? 'NYS Statutory Tax Cap (2020–2025; hidden 2026–27 ex-library)'
              : 'NYS Statutory Tax Cap Limit',
            data: capData,
            borderColor: C.amber,
            backgroundColor: C.amber,
            borderWidth: 2.5,
            pointRadius: 4,
            tension: 0.15,
            spanGaps: false
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: {
            min: 22,
            max: 33,
            grid: { color: C.grid },
            ticks: { callback: (v) => '$' + v + 'M' }
          },
          x: { grid: { display: false } }
        },
        plugins: {
          legend: { position: 'top', align: 'start' },
          tooltip: {
            callbacks: {
              label: (ctx) => `${ctx.dataset.label}: $${ctx.parsed.y.toFixed(2)}M`
            }
          }
        }
      }
    });
  }
  renderTaxCapChart('headline');
  document.getElementById('levy-headline').addEventListener('click', (e) => {
    e.target.classList.add('active');
    document.getElementById('levy-adjusted').classList.remove('active');
    renderTaxCapChart('headline');
  });
  document.getElementById('levy-adjusted').addEventListener('click', (e) => {
    e.target.classList.add('active');
    document.getElementById('levy-headline').classList.remove('active');
    renderTaxCapChart('adjusted');
  });

  // =========================================================================
  // 3. SPENDING & REVENUE CHARTS
  // =========================================================================
  let spendChart = null;
  function renderSpendingChart(fundKey) {
    if (!window.Chart) return;
    const f = D.spending2027[fundKey];
    document.getElementById('spend-sub').textContent = fundKey === 'general'
      ? 'General Fund ($28.91M) — 79.5% personal services & employee benefits.'
      : 'Highway Fund ($10.00M) — 51.9% personal services & benefits; 33.4% Matls/Supplies/Utilities.';
    const ctx = document.getElementById('chart-spending').getContext('2d');
    if (spendChart) spendChart.destroy();
    spendChart = new Chart(ctx, {
      type: 'doughnut',
      data: {
        labels: f.items.map((x) => x.label),
        datasets: [{
          data: f.items.map((x) => x.amount),
          backgroundColor: f.items.map((x) => x.color),
          borderWidth: 2,
          borderColor: '#FFFFFF'
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '56%',
        plugins: {
          legend: { position: 'bottom', labels: { boxWidth: 11, padding: 10, font: { size: 11 } } },
          tooltip: {
            callbacks: {
              label: (ctx) => `${ctx.label}: ${fmtCurr(ctx.parsed)} (${((ctx.parsed / f.total) * 100).toFixed(1)}%)`
            }
          }
        }
      }
    });
  }
  renderSpendingChart('general');
  document.getElementById('spend-gf').addEventListener('click', (e) => {
    e.target.classList.add('active');
    document.getElementById('spend-hw').classList.remove('active');
    renderSpendingChart('general');
  });
  document.getElementById('spend-hw').addEventListener('click', (e) => {
    e.target.classList.add('active');
    document.getElementById('spend-gf').classList.remove('active');
    renderSpendingChart('highway');
  });

  if (window.Chart) {
    const revTot = D.gfRevenues2025.reduce((s, x) => s + x.amount, 0);
    new Chart(document.getElementById('chart-revenues').getContext('2d'), {
      type: 'bar',
      data: {
        labels: D.gfRevenues2025.map((x) => x.label),
        datasets: [{
          label: 'FY2025 Audited ($)',
          data: D.gfRevenues2025.map((x) => x.amount / 1e6),
          backgroundColor: D.gfRevenues2025.map((x) => x.color),
          borderRadius: 5
        }]
      },
      options: {
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          x: { grid: { color: C.grid }, ticks: { callback: (v) => '$' + v + 'M' } },
          y: { grid: { display: false }, ticks: { font: { size: 11 } } }
        },
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: (ctx) => {
                const raw = D.gfRevenues2025[ctx.dataIndex].amount;
                return `${fmtCurr(raw)} (${((raw / revTot) * 100).toFixed(1)}%)`;
              }
            }
          }
        }
      }
    });
  }

  // =========================================================================
  // 4. RESERVES & DEBT CHARTS
  // =========================================================================
  if (window.Chart) {
    new Chart(document.getElementById('chart-reserves').getContext('2d'), {
      type: 'bar',
      data: {
        labels: D.audited.map((a) => 'FY' + a.year),
        datasets: [
          { label: 'GF Unassigned',      data: D.audited.map((a) => a.gfUnassigned / 1e6), backgroundColor: C.navy },
          { label: 'GF Restricted/Other',data: D.audited.map((a) => a.gfOtherFB / 1e6),    backgroundColor: C.navyMid },
          { label: 'Highway Fund',       data: D.audited.map((a) => a.hwFB / 1e6),         backgroundColor: C.forest },
          { label: 'Special Districts',  data: D.audited.map((a) => a.sdFB / 1e6),         backgroundColor: C.sage },
          { label: 'Capital & Debt Svc', data: D.audited.map((a) => (a.capFB + a.otherFB) / 1e6), backgroundColor: C.slateLight }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          x: { stacked: true, grid: { display: false } },
          y: { stacked: true, grid: { color: C.grid }, ticks: { callback: (v) => '$' + v + 'M' } }
        },
        plugins: {
          legend: { position: 'top', labels: { boxWidth: 11, font: { size: 11 } } },
          tooltip: {
            callbacks: { label: (ctx) => `${ctx.dataset.label}: $${ctx.parsed.y.toFixed(2)}M` }
          }
        }
      }
    });

    new Chart(document.getElementById('chart-debt').getContext('2d'), {
      type: 'bar',
      data: {
        labels: D.debtSchedule.map((d) => d.period),
        datasets: [
          { label: 'Principal', data: D.debtSchedule.map((d) => d.principal / 1e6), backgroundColor: C.navy, borderRadius: 3 },
          { label: 'Interest',  data: D.debtSchedule.map((d) => d.interest / 1e6),  backgroundColor: C.amber, borderRadius: 3 }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          x: { stacked: true, grid: { display: false }, ticks: { font: { size: 11 } } },
          y: { stacked: true, grid: { color: C.grid }, ticks: { callback: (v) => '$' + v + 'M' } }
        },
        plugins: {
          legend: { position: 'top', align: 'start' },
          tooltip: {
            callbacks: {
              label: (ctx) => `${ctx.dataset.label}: $${ctx.parsed.y.toFixed(2)}M/yr`
            }
          }
        }
      }
    });
  }

  // =========================================================================
  // 5. LONG-TERM COST PRESSURES (NYSHIP, PENSIONS, OPEB SENSITIVITY)
  // =========================================================================
  if (window.Chart) {
    new Chart(document.getElementById('chart-nyship').getContext('2d'), {
      type: 'line',
      data: {
        labels: D.nyship.map((n) => String(n.year)),
        datasets: [
          {
            label: 'Family Coverage',
            data: D.nyship.map((n) => n.family),
            borderColor: C.rose,
            backgroundColor: 'rgba(158, 59, 51, 0.08)',
            fill: true,
            borderWidth: 2.5,
            pointRadius: 4,
            tension: 0.2
          },
          {
            label: 'Single Coverage',
            data: D.nyship.map((n) => n.single),
            borderColor: C.navy,
            backgroundColor: 'rgba(20, 42, 74, 0.06)',
            fill: true,
            borderWidth: 2.5,
            pointRadius: 4,
            tension: 0.2
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: { min: 10000, max: 48000, grid: { color: C.grid }, ticks: { callback: (v) => '$' + (v / 1000) + 'k' } },
          x: { grid: { display: false } }
        },
        plugins: {
          legend: { position: 'top', align: 'start' },
          tooltip: { callbacks: { label: (ctx) => `${ctx.dataset.label}: ${fmtCurr(ctx.parsed.y)}/yr` } }
        }
      }
    });

    new Chart(document.getElementById('chart-pensions').getContext('2d'), {
      type: 'line',
      data: {
        labels: D.pensionRates.map((p) => p.projected ? `${p.year}*` : String(p.year)),
        datasets: [
          {
            label: 'PFRS (Police) % of Payroll',
            data: D.pensionRates.map((p) => p.pfrs),
            borderColor: C.amber,
            backgroundColor: 'rgba(180, 123, 43, 0.1)',
            fill: true,
            borderWidth: 2.5,
            pointRadius: 4,
            tension: 0.2
          },
          {
            label: 'ERS (General Employees) % of Payroll',
            data: D.pensionRates.map((p) => p.ers),
            borderColor: C.forest,
            backgroundColor: 'rgba(35, 91, 66, 0.08)',
            fill: true,
            borderWidth: 2.5,
            pointRadius: 4,
            tension: 0.2
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: { min: 0, max: 42, grid: { color: C.grid }, ticks: { callback: (v) => v + '%' } },
          x: { grid: { display: false } }
        },
        plugins: {
          legend: { position: 'top', align: 'start' },
          tooltip: { callbacks: { label: (ctx) => `${ctx.dataset.label}: ${ctx.parsed.y.toFixed(1)}%` } }
        }
      }
    });
  }

  // OPEB & LT Obligations Sensitivity Switcher
  function renderScenario(key) {
    const sc = D.ltScenarios[key];
    const total = sc.debtOther + sc.pension + sc.opeb;
    const perCap = total / D.meta.population;
    const baseTot = D.ltScenarios.base.debtOther + D.ltScenarios.base.pension + D.ltScenarios.base.opeb;
    const delta = total - baseTot;

    document.getElementById('stress-cards').innerHTML = `
      <div class="stress-card">
        <div class="stress-card-title">Bonds, BANs &amp; Leave</div>
        <div class="stress-card-val num">${fmtM(sc.debtOther)}</div>
        <div class="mini-stat-note">GO $43.0M + Prem/BAN/Leave</div>
      </div>
      <div class="stress-card">
        <div class="stress-card-title">Net Pension Liability</div>
        <div class="stress-card-val num">${key === 'rateUp' ? '$0.61M (PFRS)' : fmtM(sc.pension)}</div>
        <div class="mini-stat-note">${key === 'rateUp' ? 'ERS shifts to -$2.21M asset' : 'ERS (93.1% funded) &amp; PFRS (87.5%)'}</div>
      </div>
      <div class="stress-card">
        <div class="stress-card-title">Total OPEB Liability</div>
        <div class="stress-card-val num">${fmtM(sc.opeb)}</div>
        <div class="mini-stat-note">147 retirees / 116 actives (GASB 75)</div>
      </div>
      <div class="stress-card" style="background:#FFFFFF; border-color:${delta > 0 ? C.amber : C.forest};">
        <div class="stress-card-title">Total Debt &amp; LT Oblig.</div>
        <div class="stress-card-val num">${fmtM(total)}</div>
        <div class="mini-stat-note">${fmtCurr(perCap)}/resident ${delta !== 0 ? `(${delta > 0 ? '+' : '-'}${fmtM(Math.abs(delta))})` : '(Audited Base)'}</div>
      </div>
    `;
    document.getElementById('stress-note').innerHTML = `<strong>${sc.label}:</strong> ${sc.note}`;
  }
  renderScenario('base');
  document.querySelectorAll('[data-scen]').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('[data-scen]').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      renderScenario(btn.dataset.scen);
    });
  });

  // =========================================================================
  // 6. SPECIAL DISTRICTS SCORECARD & FILTER
  // =========================================================================
  function renderDistricts(cat) {
    const rows = cat === 'All'
      ? D.specialDistricts
      : D.specialDistricts.filter((d) => d.cat === cat);

    const tbody = document.getElementById('districts-table-body');
    tbody.innerHTML = rows.map((d) => {
      const badgeCls = d.status === 'Strong Available FB'
        ? 'badge-green'
        : (d.status === 'Modest Available FB'
          ? 'badge-slate'
          : (d.status === 'Fund Deficit' ? 'badge-rose' : 'badge-amber'));
      const chgStyle = d.chg25 < 0 ? 'color:#9E3B33;' : (d.chg25 > 0 ? 'color:#235B42;' : '');
      const restNote = d.restricted25 > 0 ? `<div style="font-size:0.72rem;color:#4E5B6B;">(${fmtCurr(d.restricted25)} restr.)</div>` : '';
      return `
        <tr>
          <td>
            <strong>${d.name}</strong>
            <div style="font-size:0.78rem;color:#4E5B6B;margin-top:0.15rem;">${d.note}</div>
          </td>
          <td>${d.cat}</td>
          <td class="r">${fmtCurr(d.rev25)}</td>
          <td class="r" style="${chgStyle}">${fmtCurrSigned(d.chg25)}</td>
          <td class="r" style="${d.fb25 < 0 ? 'color:#9E3B33;font-weight:700;' : ''}">${fmtCurr(d.fb25)}${restNote}</td>
          <td class="r" style="${d.assigned25 < 0 ? 'color:#9E3B33;font-weight:700;' : ''}">${fmtCurr(d.assigned25)}</td>
          <td class="r">${d.levy27 === 0 ? 'User Fees' : fmtCurr(d.levy27)}</td>
          <td><span class="badge ${badgeCls}">${d.status}</span></td>
        </tr>
      `;
    }).join('');
  }
  renderDistricts('All');
  document.querySelectorAll('#district-filters .pill-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('#district-filters .pill-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      renderDistricts(btn.dataset.cat);
    });
  });

  // =========================================================================
  // 7. OFFICIAL SOURCE DOCUMENTS GRID (WITH STAGE 1 SHA-256 CHECKSUMS)
  // =========================================================================
  function renderSources(hashByUrl) {
    const srcGrid = document.getElementById('sources-grid');
    srcGrid.innerHTML = D.sources.map((s) => {
      const info = hashByUrl && hashByUrl.get(s.url);
      const hashHtml = info
        ? `<div class="source-hash">SHA-256: ${info.sha256.slice(0, 16)}&hellip; &middot; ${(info.size_bytes / 1048576).toFixed(2)} MB &middot; Locked</div>`
        : '';
      return `
        <a class="source-card" href="${s.url}" target="_blank" rel="noopener">
          <div class="source-cat">${s.category}</div>
          <div class="source-title">${s.title} &rarr;</div>
          ${hashHtml}
        </a>
      `;
    }).join('');
  }
  renderSources(null);

  // Hydrate SHA-256 fingerprints directly from published Stage 1 audit report
  if (window.fetch) {
    fetch('data/01_quote_audit_report.json')
      .then((r) => (r.ok ? r.json() : null))
      .then((rep) => {
        if (!rep || !rep.documents) return;
        const byUrl = new Map();
        Object.values(rep.documents).forEach((doc) => {
          if (doc && doc.url && doc.sha256) byUrl.set(doc.url, doc);
        });
        renderSources(byUrl);
      })
      .catch(() => {});

    // Hydrate live monthly portal monitor status from data/update_check.json
    fetch('data/update_check.json')
      .then((r) => (r.ok ? r.json() : null))
      .then((upd) => {
        const el = document.getElementById('portal-monitor-status');
        if (!el || !upd) return;
        const badge = upd.status === 'up_to_date'
          ? `Up to date (${upd.live_document_count}/${upd.baseline_document_count} filings matched)`
          : `${upd.new_documents_count} new / ${upd.removed_documents_count} removed filing(s) detected — queued for Stage 1–4 review`;
        el.innerHTML = `<strong>Monthly Portal Monitor (Last Checked ${upd.last_checked_date}):</strong> ${badge} on <code class="code-inline">bedfordny.gov</code>. Scheduled monthly on the 1st (automated detection; human-gated incorporation).`;
      })
      .catch(() => {});
  }

  // =========================================================================
  // 8. OPEN DATA CSV EXPORTS & PYTHON QUICKSTART COPY
  // =========================================================================
  function csvCell(v) {
    if (v === null || v === undefined) return '';
    const s = String(v);
    return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  }

  function downloadCsv(headers, rows, filename) {
    const lines = [headers.map(csvCell).join(',')];
    rows.forEach((row) => lines.push(row.map(csvCell).join(',')));
    const blob = new Blob([lines.join('\r\n') + '\r\n'], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  const csvBudgetsBtn = document.getElementById('csv-budgets');
  if (csvBudgetsBtn) {
    csvBudgetsBtn.addEventListener('click', () => {
      const cols = ['year', 'status', 'twExp', 'twRev', 'twAppFB', 'twLevy', 'av', 'twRate', 'allApprop', 'allLevy', 'allLevyWithLib', 'capLimit', 'headroom'];
      downloadCsv(cols, D.budgets.map((b) => cols.map((k) => b[k])), 'bedford-budgets-taxcap-2018-2027.csv');
    });
  }

  const csvAuditedBtn = document.getElementById('csv-audited');
  if (csvAuditedBtn) {
    csvAuditedBtn.addEventListener('click', () => {
      const cols = ['year', 'gfRev', 'gfExp', 'gfChg', 'gfUnassigned', 'gfOtherFB', 'gfTotalFB', 'hwFB', 'sdFB', 'capFB', 'otherFB', 'totFB', 'totCash', 'daysCash', 'goBonds', 'bans', 'nplERS', 'nplPFRS', 'opeb', 'totNetPos', 'unrestrictedNP', 'dsTotal', 'pensionPaid', 'opebPaid', 'salesTax', 'mortgageTax', 'safetyInsp'];
      downloadCsv(cols, D.audited.map((a) => cols.map((k) => a[k])), 'bedford-audited-financials-fy2021-fy2025.csv');
    });
  }

  const csvDistrictsBtn = document.getElementById('csv-districts');
  if (csvDistrictsBtn) {
    csvDistrictsBtn.addEventListener('click', () => {
      const cols = ['name', 'cat', 'rev25', 'exp25', 'trf25', 'chg25', 'fb25', 'restricted25', 'assigned25', 'levy27', 'status', 'note'];
      downloadCsv(cols, D.specialDistricts.map((d) => cols.map((k) => d[k])), 'bedford-special-districts-fy2025.csv');
    });
  }

  const csvDebtBtn = document.getElementById('csv-debt');
  if (csvDebtBtn) {
    csvDebtBtn.addEventListener('click', () => {
      const cols = ['label', 'principal', 'interest', 'totalPrin', 'totalInt'];
      downloadCsv(cols, D.debtSchedule.map((d) => cols.map((k) => d[k])), 'bedford-go-bond-schedule-2025.csv');
    });
  }

  // Update Python snippet BASE URL dynamically to match live host (local or GitHub Pages)
  const pyCodeEl = document.getElementById('py-quickstart-code');
  const copyPyBtn = document.getElementById('copy-py-btn');
  if (pyCodeEl) {
    const baseUrl = window.location.href.replace(/[#?].*$/, '').replace(/\/[^/]*\.html$/i, '').replace(/\/$/, '') + '/data';
    const snippet = [
      'import pandas as pd, requests',
      '',
      `BASE = "${baseUrl}"`,
      'data = requests.get(f"{BASE}/bedford_data.json").json()',
      'pkt  = requests.get(f"{BASE}/02_analysis_packet.json").json()',
      '',
      'budgets   = pd.DataFrame(data["budgets"])',
      'districts = pd.DataFrame(data["specialDistricts"])',
      'print(budgets[["year", "allLevy", "capLimit", "headroom"]])',
      'print("Stage 2 invariants passed:", pkt["invariants_passed"])',
    ].join('\n');
    pyCodeEl.querySelector('code').textContent = snippet;

    if (copyPyBtn) {
      copyPyBtn.addEventListener('click', async () => {
        try {
          await navigator.clipboard.writeText(snippet);
          copyPyBtn.textContent = 'Copied!';
        } catch (e) {
          copyPyBtn.textContent = 'Select & copy below';
        }
        setTimeout(() => { copyPyBtn.textContent = 'Copy Python snippet'; }, 1800);
      });
    }
  }
})();
