(() => {
  const serverErrorSummary = document.querySelector('[data-error-summary]');
  if (serverErrorSummary instanceof HTMLElement) serverErrorSummary.focus();

  const tabs = [...document.querySelectorAll('[data-reconciliation-tab]')];
  const panels = [...document.querySelectorAll('[data-reconciliation-panel]')];

  const activateTab = (id, updateUrl = false) => {
    const selectedPanel = panels.find(panel => panel.id === id);
    if (!selectedPanel) return;
    panels.forEach(panel => { panel.hidden = panel !== selectedPanel; });
    tabs.forEach(tab => {
      const active = tab.getAttribute('href') === `#${id}`;
      if (active) tab.setAttribute('aria-current', 'page');
      else tab.removeAttribute('aria-current');
    });
    if (updateUrl) history.replaceState(null, '', `#${id}`);
  };

  if (tabs.length && panels.length) {
    const initial = window.location.hash.slice(1);
    activateTab(panels.some(panel => panel.id === initial) ? initial : 'visao-geral');
    tabs.forEach(tab => tab.addEventListener('click', event => {
      const id = tab.getAttribute('href').slice(1);
      if (!panels.some(panel => panel.id === id)) return;
      event.preventDefault();
      activateTab(id, true);
      document.getElementById(id)?.scrollIntoView({ block: 'start' });
    }));
    window.addEventListener('hashchange', () => activateTab(window.location.hash.slice(1)));
  }

  const ACCEPTED_EXTENSIONS = ['ofx', 'qfx', 'csv', 'xlsx', 'pdf'];
  const formatSize = bytes => (bytes >= 1048576
    ? `${(bytes / 1048576).toLocaleString('pt-BR', { maximumFractionDigits: 1 })} MiB`
    : `${Math.max(1, Math.round(bytes / 1024)).toLocaleString('pt-BR')} KiB`);

  document.querySelectorAll('[data-reconciliation-dropzone]').forEach(dropzone => {
    const input = dropzone.querySelector('input[type=file]');
    if (!(input instanceof HTMLInputElement)) return;
    const list = document.getElementById(`${input.id}-files`);
    const form = dropzone.closest('form');
    const company = form?.querySelector('select[name="company"]');
    const error = form?.querySelector('[data-file-error]');
    const submit = form?.querySelector('[data-upload-submit]');
    if (!list || !form) return;
    const maxFiles = Number(dropzone.dataset.maxFiles || 20);
    const maxBytes = Number(dropzone.dataset.maxBytes || 26214400);

    const problemsFor = files => {
      const problems = [];
      if (files.length > maxFiles) problems.push(`Envie no máximo ${maxFiles} arquivos por vez.`);
      files.forEach(file => {
        const extension = file.name.split('.').pop()?.toLowerCase() || '';
        if (!ACCEPTED_EXTENSIONS.includes(extension)) problems.push(`${file.name}: formato não aceito.`);
        else if (file.size > maxBytes) problems.push(`${file.name}: acima de ${formatSize(maxBytes)}.`);
      });
      return problems;
    };

    const update = () => {
      const files = [...(input.files || [])];
      const problems = problemsFor(files);
      list.replaceChildren(...files.map(file => {
        const item = document.createElement('li');
        const extension = file.name.split('.').pop()?.toLowerCase() || '';
        if (!ACCEPTED_EXTENSIONS.includes(extension) || file.size > maxBytes) item.classList.add('is-invalid');
        const name = document.createElement('span');
        name.textContent = file.name;
        name.title = file.name;
        const size = document.createElement('span');
        size.textContent = formatSize(file.size);
        item.append(name, size);
        return item;
      }));
      list.hidden = files.length === 0;
      if (error) {
        error.textContent = problems.join(' ');
        error.hidden = problems.length === 0;
      }
      input.setCustomValidity(problems.join(' '));
      if (submit instanceof HTMLButtonElement) {
        const single = submit.dataset.singleLabel || 'Importar arquivos';
        submit.textContent = files.length > 1 ? `Importar ${files.length} arquivos` : single;
      }
    };
    input.addEventListener('change', update);
    company?.addEventListener('change', update);
    ['dragenter', 'dragover'].forEach(eventName => dropzone.addEventListener(eventName, event => {
      event.preventDefault();
      dropzone.classList.add('is-dragging');
    }));
    ['dragleave', 'drop'].forEach(eventName => dropzone.addEventListener(eventName, event => {
      event.preventDefault();
      dropzone.classList.remove('is-dragging');
    }));
    dropzone.addEventListener('drop', event => {
      if (!event.dataTransfer?.files?.length) return;
      input.files = event.dataTransfer.files;
      input.dispatchEvent(new Event('change', { bubbles: true }));
    });
    form.addEventListener('submit', event => {
      const company = form.querySelector('select[name="company"]');
      if (company instanceof HTMLSelectElement && !company.value) {
        event.preventDefault();
        company.setAttribute('aria-invalid', 'true');
        const companySearch = form.querySelector('[data-company-search]');
        if (companySearch instanceof HTMLInputElement && !companySearch.hidden) {
          companySearch.setAttribute('aria-invalid', 'true');
          companySearch.focus();
        } else {
          company.focus();
        }
        return;
      }
      if (!input.files?.length) {
        event.preventDefault();
        const message = 'Selecione ao menos um arquivo OFX, CSV, XLSX ou PDF.';
        input.setCustomValidity(message);
        if (error) {
          error.textContent = message;
          error.hidden = false;
        }
        input.focus();
        return;
      }
      if (problemsFor([...input.files]).length) {
        event.preventDefault();
        update();
        input.focus();
        return;
      }
      if (submit instanceof HTMLButtonElement) {
        submit.disabled = true;
        submit.setAttribute('aria-busy', 'true');
        submit.textContent = 'Enviando…';
      }
    });
    update();
  });

  document.querySelectorAll('[data-reconciliation-upload]').forEach(form => {
    const company = form.querySelector('select[name="company"]');
    const account = form.querySelector('[data-financial-account-select]');
    if (!(company instanceof HTMLSelectElement) || !(account instanceof HTMLSelectElement)) return;
    const help = form.querySelector('[data-financial-account-help]');
    const purpose = form.querySelector('select[name="purpose"]');
    const origin = form.querySelector('select[name="origin"]');
    const files = form.querySelector('input[type="file"]');
    const ledgerHelp = form.querySelector('[data-ledger-help]');
    const planLink = form.querySelector('[data-ledger-plan-link]');
    const updatePurpose = () => {
      const independent = purpose?.value === 'independent_ledger';
      if (independent && origin) origin.value = 'accounting';
      if (files) files.accept = independent ? '.csv' : '.ofx,.qfx,.csv,.xlsx,.pdf';
      if (independent && ledgerHelp) ledgerHelp.open = true;
      const label = form.querySelector('.reconciliation-dropzone-copy small');
      // D-398: the direct-use form has no purpose choice; keep its own help text.
      if (label && purpose) label.textContent = independent
        ? 'CSV de partidas completas · até 20 arquivos de 25 MiB'
        : 'OFX, CSV, XLSX ou PDF · até 20 arquivos de 25 MiB';
    };
    purpose?.addEventListener('change', updatePurpose);
    updatePurpose();

    const updateAccounts = () => {
      const companyId = company.value;
      if (planLink) {
        const target = new URL(planLink.href);
        if (companyId) target.searchParams.set('company', companyId);
        else target.searchParams.delete('company');
        planLink.href = target.href;
      }
      if (companyId) {
        company.removeAttribute('aria-invalid');
        form.querySelector('[data-company-search]')?.removeAttribute('aria-invalid');
      }
      let available = 0;
      [...account.options].forEach(option => {
        const ownerId = option.dataset.companyId;
        // Accounts no longer repeat the company name, so they only appear once a company is chosen.
        const permitted = !ownerId || (Boolean(companyId) && ownerId === companyId);
        option.hidden = !permitted;
        option.disabled = !permitted;
        if (permitted && ownerId) available += 1;
      });
      if (account.selectedOptions[0]?.disabled) account.value = '';
      account.disabled = !companyId || available === 0;
      if (!help) return;
      help.textContent = !companyId ? 'Escolha a empresa para ver as contas.' : available
        ? `${available} conta${available === 1 ? '' : 's'} da empresa`
        : 'Empresa sem conta cadastrada';
    };
    company.addEventListener('change', updateAccounts);
    updateAccounts();

    // D-473: a new account is configured inside step 2; the steps show what is done.
    const newAccount = form.querySelector('[data-new-account-fields]');
    const ledgerField = form.querySelector('[data-new-account-ledger]');
    const inflow = form.querySelector('select[name="new_inflow_side"]');
    let inflowTouched = false;
    inflow?.addEventListener('change', () => { inflowTouched = true; });
    const updateNewAccount = () => {
      const option = account.selectedOptions[0];
      const kind = option && !option.disabled ? option.dataset.newAccount || '' : '';
      if (newAccount) {
        newAccount.hidden = !kind;
        newAccount.disabled = !kind;
      }
      if (ledgerField) ledgerField.hidden = kind !== 'chart';
      // D-504: a chart account needs no bank nor branch; only the statement-only account does.
      form.querySelectorAll('[data-new-account-bank], [data-new-account-help-statement]').forEach(item => { item.hidden = kind === 'chart'; });
      form.querySelectorAll('[data-new-account-help-chart]').forEach(item => { item.hidden = kind !== 'chart'; });
      if (inflow instanceof HTMLSelectElement && kind === 'chart' && !inflowTouched && option.dataset.inflowSide) {
        inflow.value = option.dataset.inflowSide;
      }
    };
    const steps = [...form.querySelectorAll('[data-upload-step]')];
    const updateSteps = () => {
      const done = {
        company: Boolean(company.value),
        account: Boolean(account.value) || (account.disabled && Boolean(company.value)),
        file: Boolean(files?.files?.length),
      };
      let current = false;
      steps.forEach(step => {
        const finished = Boolean(done[step.dataset.uploadStep]);
        step.dataset.stepState = finished ? 'done' : current ? '' : 'current';
        if (!finished) current = true;
      });
    };
    // D-498: the OFX chosen in step 3 fills the new account in step 2 (bank, branch and
    // account from BANKACCTFROM, month from DTSTART); the server reads the same file (D-473).
    const bankField = form.querySelector('input[name="new_bank_code"]');
    const referenceField = form.querySelector('input[name="new_account_reference"]');
    const monthField = form.querySelector('input[name="statement_month"]');
    const readNote = document.createElement('p');
    readNote.className = 'field-help upload-new-account-read';
    readNote.setAttribute('role', 'status');
    readNote.hidden = true;
    newAccount?.querySelector('.upload-new-account-grid')?.before(readNote);
    const ofxTag = (text, tag) => {
      const match = text.match(new RegExp(`<${tag}>\\s*([^<\\r\\n]+)`, 'i'));
      return match ? match[1].trim() : '';
    };
    const fillFromOfx = async () => {
      const ofx = [...(files?.files || [])].find(file => /\.(ofx|qfx)$/i.test(file.name));
      readNote.hidden = true;
      if (!ofx || ofx.size > 26214400) return;
      let text = '';
      try {
        text = await ofx.text();
      } catch (error) {
        return;
      }
      const bank = ofxTag(text, 'BANKID');
      const branch = ofxTag(text, 'BRANCHID');
      const number = ofxTag(text, 'ACCTID');
      if (!bank || !number) return;
      if (bankField instanceof HTMLInputElement) bankField.value = bank;
      if (referenceField instanceof HTMLInputElement) referenceField.value = [branch, number].filter(Boolean).join(' ');
      const start = ofxTag(text, 'DTSTART');
      if (monthField instanceof HTMLInputElement && /^\d{6}/.test(start)) {
        monthField.value = `${start.slice(0, 4)}-${start.slice(4, 6)}`;
      }
      readNote.textContent = `Lido de ${ofx.name}: banco ${bank}${branch ? `, agência ${branch}` : ''}, conta ${number}. Não precisa digitar.`;
      readNote.hidden = false;
    };
    files?.addEventListener('change', fillFromOfx);
    account.addEventListener('change', () => { updateNewAccount(); updateSteps(); });
    company.addEventListener('change', () => { updateNewAccount(); updateSteps(); });
    files?.addEventListener('change', updateSteps);
    updateNewAccount();
    updateSteps();
  });

  // Running imports report progress in place; a finished run reloads the page so the
  // metrics and row actions reflect the final state, unless someone is mid-task.
  const liveRuns = [...document.querySelectorAll('tr[data-run-status-url]')]
    .filter(row => ['waiting', 'processing'].includes(row.dataset.runState));
  if (liveRuns.length) {
    const busy = () => {
      const active = document.activeElement;
      return active instanceof HTMLInputElement || active instanceof HTMLTextAreaElement
        || active instanceof HTMLSelectElement
        || [...document.querySelectorAll('[data-modal]')].some(modal => !modal.hidden);
    };
    let finished = false;
    const poll = async () => {
      if (document.hidden) { window.setTimeout(poll, 4000); return; }
      await Promise.all(liveRuns.map(async row => {
        try {
          const response = await fetch(row.dataset.runStatusUrl, { headers: { Accept: 'application/json' }, credentials: 'same-origin' });
          if (!response.ok) return;
          const run = await response.json();
          const progress = row.querySelector('[data-run-progress]');
          const label = row.querySelector('[data-run-state-label]');
          if (progress) progress.textContent = `${run.processed}/${run.total ?? '?'}`;
          if (label) label.textContent = run.state_label;
          if (!['waiting', 'processing'].includes(run.state)) finished = true;
        } catch (_error) { /* next tick retries */ }
      }));
      if (finished && !busy()) { window.location.reload(); return; }
      window.setTimeout(poll, 4000);
    };
    window.setTimeout(poll, 4000);
  }

  document.querySelectorAll('[data-reconciliation-confirm-form]').forEach(form => {
    const entry = form.querySelector('select[name="entry_id"]');
    const amount = form.querySelector('input[name="amount_brl"]');
    const limit = form.querySelector('[data-reconciliation-allocation-limit]');
    if (!(entry instanceof HTMLSelectElement) || !(amount instanceof HTMLInputElement)) return;
    const updateLimit = () => {
      const maximum = entry.selectedOptions[0]?.dataset.allocationLimit;
      if (!maximum) return;
      amount.max = maximum;
      const current = Number(amount.value.replace(',', '.'));
      if (!Number.isFinite(current) || current <= 0 || current > Number(maximum)) amount.value = maximum;
      if (limit) limit.textContent = `Você pode alocar até R$ ${Number(maximum).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} neste lançamento.`;
    };
    entry.addEventListener('change', updateLimit);
    updateLimit();
  });

  document.querySelectorAll('[data-reconciliation-mapping-form]').forEach(form => {
    const selects = Object.fromEntries(
      [...form.querySelectorAll('[data-mapping-field]')].map(select => [select.dataset.mappingField, select]),
    );
    const signedAmount = selects.amount;
    const debit = selects.debit;
    const credit = selects.credit;
    const feedback = form.querySelector('[data-mapping-strategy-error]');
    if (!(signedAmount instanceof HTMLSelectElement)
      || !(debit instanceof HTMLSelectElement)
      || !(credit instanceof HTMLSelectElement)) return;

    const validateStrategy = () => {
      const hasSignedAmount = Boolean(signedAmount.value);
      const hasSplitAmount = Boolean(debit.value || credit.value);
      const message = !hasSignedAmount && !hasSplitAmount
        ? 'Escolha Valor com sinal ou pelo menos uma coluna de débito/crédito.'
        : hasSignedAmount && hasSplitAmount
          ? 'Use uma única estratégia: Valor com sinal ou Débito/Crédito.'
          : '';
      signedAmount.setCustomValidity(message);
      signedAmount.toggleAttribute('aria-invalid', Boolean(message));
      if (feedback instanceof HTMLElement) {
        feedback.textContent = message;
        feedback.hidden = !message;
      }
      return !message;
    };
    [signedAmount, debit, credit].forEach(select => select.addEventListener('change', validateStrategy));
    form.addEventListener('submit', event => {
      if (validateStrategy()) return;
      event.preventDefault();
      signedAmount.focus();
      signedAmount.reportValidity();
    });
  });
})();
