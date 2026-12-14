(() => {
  const offline = window.decoFlairOffline;
  const scriptRoot = offline ? null : new URL(".", document.currentScript.src);
  const resource = path => offline ? offline.resource("/" + path) : new URL(path, scriptRoot);
  const number = new Intl.NumberFormat("ro-RO", { maximumFractionDigits: 3 });
  const resultRows = [
    { name: "ADRo-FIX · lipire", rate: 2, base: "surface", unit: "kg", pack: 4, denominator: "m²" },
    { name: "ADRo Prime · amorsă", rate: 0.1, base: "surface", unit: "l", pack: 1, denominator: "m²" },
    { name: "ADRo Optim · vopsea", rate: 0.45, base: "surface", unit: "kg", pack: 4, denominator: "m²" },
    { name: "ADRo-Kit A+B · îmbinări", rate: 3, base: "joints", unit: "kg", pack: 3, denominator: "m²" },
    { name: "ADRo Quartz · chituire", rate: 0.1, base: "filler", unit: "kg", pack: 1.5, denominator: "m liniari" },
  ];
  const unitLabels = { m: "m", "m²": "m²", m2: "m²", pcs: "buc.", pc: "buc.", pce: "buc.", unit: "buc.", piece: "buc.", units: "buc." };
  const enc = encodeURIComponent;
  const roundPack = value => value ? Math.ceil(value - 1e-9) : 0;
  const stringKey = value => value.toLocaleLowerCase("ro").normalize("NFD").replace(/\p{Diacritic}/gu, "");
  const readNumber = (row, key) => row.querySelector(`[name="${key}"]`).valueAsNumber;
  const padHeight = img => { img.style.objectFit = "contain"; };
  function addOption(select, value, label) { select.add(new Option(label, value)); }

  function resultList(target, rows, description) {
    const intro = document.createElement("p");
    intro.textContent = description;
    const list = document.createElement("ul");
    list.className = "material-results";
    for (const [title, detail] of rows) {
      const row = list.appendChild(document.createElement("li"));
      row.appendChild(document.createElement("strong")).textContent = title;
      row.appendChild(document.createElement("span")).textContent = detail;
    }
    target.replaceChildren(intro, list);
  }

  function setupMaterials(data, kind) {
    const form = document.querySelector(`[data-${kind}]`);
    if (!form) return;
    const exterior = kind === "exterior";
    const models = new Map(data[kind].map(row => [row.id, row]));
    const container = form.querySelector("[data-rows]");
    const results = form.parentElement.querySelector("[data-results]");
    const rates = form.querySelector("[data-rates]");
    if (rates) resultRows.forEach((row, i) => rates.insertAdjacentHTML("beforeend",
      `<label>${row.name} (${row.unit}/${row.denominator})<input name="rate-${i}" type="number" step="0.001" min="0" max="100" value="${row.rate}" required></label>`));
    const reset = () => { results.textContent = ""; };
    function syncRemoveButtons() {
      const onlyOne = container.children.length === 1;
      for (const button of container.querySelectorAll("[data-remove]")) button.hidden = onlyOne;
    }
    function addRow() {
      const row = document.createElement("fieldset");
      row.innerHTML = `<legend>Profil</legend><div class="project-fields">
        <label class="tool-wide">Model<select name="model" ${exterior ? "" : "required"}></select></label>
        ${exterior ? `<label>Număr de bare montate<input type="number" name="count" min="1" max="10000" value="1" required></label>
        <label>Lungime montată pe bară (m)<input type="number" name="length" min="0.001" max="20" step="0.001" value="2" required></label>
        <label>Lățime de lipire (mm)<input type="number" name="width" min="1" max="3000" step="0.1" required></label>
        <label>Grosime (mm)<input type="number" name="depth" min="1" max="3000" step="0.1" required></label>` :
        `<label><span>Cantitate (<span data-unit>alege modelul</span>)</span><input type="number" name="quantity" min="0.01" max="20000" step="0.01" required></label>`}
        <button class="button secondary" type="button" data-remove>Elimină rândul</button></div>`;
      container.append(row);
      const select = row.querySelector("select");
      addOption(select, "", exterior ? "Introdu dimensiunile manual" : "Alege modelul");
      for (const item of models.values()) addOption(select, item.id, `${item.code} · ${item.label}`);
      select.addEventListener("change", () => {
        const match = models.get(select.value);
        if (exterior && match) {
          row.querySelector('[name="width"]').value = match.width ?? "";
          row.querySelector('[name="depth"]').value = match.depth ?? "";
          row.querySelector('[name="length"]').value = match.length / 1000;
        } else if (!exterior) {
          row.querySelector("[data-unit]").textContent = unitLabels[match?.unit] || "alege modelul";
        }
      });
      row.querySelector("[data-remove]").addEventListener("click", () => {
        if (container.children.length === 1) return;
        const focusTarget = row.nextElementSibling || row.previousElementSibling;
        row.remove();
        syncRemoveButtons();
        focusTarget.querySelector("select").focus();
        reset();
      });
      syncRemoveButtons();
      reset();
      return select;
    }
    addRow();
    form.querySelector("[data-add]").addEventListener("click", () => {
      if (container.children.length < 50) addRow().focus();
    });
    form.addEventListener("input", reset);
    form.addEventListener("submit", event => {
      event.preventDefault();
      if (exterior) {
        let surface = 0, jointArea = 0, fillerLength = 0, linear = 0;
        for (const row of container.children) {
          const length = readNumber(row, "length") * readNumber(row, "count");
          const width = readNumber(row, "width") / 1000;
          const depth = readNumber(row, "depth") / 1000;
          linear += length;
          surface += length * width;
          jointArea += length / 2 * width * depth / 2;
          fillerLength += length / 2 * width * 2.5;
        }
        const bases = { surface, joints: jointArea, filler: fillerLength };
        const items = resultRows.map((row, i) => {
          const amount = bases[row.base] * readNumber(form, `rate-${i}`);
          const pack = i === 0 && amount <= 1.5 ? 1.5 : row.pack;
          const tubes = roundPack(amount / 0.31);
          const count = roundPack(amount / pack);
          const alternative = row.base === "filler" ? ` / ${tubes} ${tubes === 1 ? "tub" : "tuburi"} (alternativ)` : "";
          return [row.name, `${number.format(amount)} ${row.unit} · ${count} ${count === 1 ? "ambalaj" : "ambalaje"} × ${number.format(pack)} ${row.unit}${alternative}`];
        });
        resultList(results, items, `${number.format(linear)} m montați · ${number.format(surface)} m² de lipire`);
      } else {
        const totals = new Map();
        const increment = (glue, amount) => {
          if (glue && amount > 0) totals.set(glue, (totals.get(glue) || 0) + amount);
        };
        for (const row of container.children) {
          const profile = models.get(row.querySelector("select").value);
          const quantity = readNumber(row, "quantity");
          increment(profile.glue, profile.perUnit * quantity);
          increment(profile.joint, profile.jointPerUnit * quantity);
        }
        resultList(results, [...totals].map(([glue, amount]) => {
          const count = roundPack(amount);
          return [glue, `${count} ${count === 1 ? "cartuș" : "cartușe"} · consum estimat ${number.format(amount)} cartușe`];
        }), "Total pe tip de adeziv");
      }
    });
  }

  function setupQuote(data) {
    const form = document.querySelector("[data-quote]");
    if (!form) return;
    const fields = form.elements;
    const search = form.querySelector("[data-model-search]");
    const status = form.querySelector("[data-quote-status]");
    const actions = form.querySelector("[data-quote-actions]");
    const preview = document.querySelector("[data-model-preview]");
    const share = form.querySelector("[data-quote-share]");
    const pdf = form.querySelector("[data-quote-pdf]");
    const email = form.querySelector("[data-quote-email]");
    const draft = form.querySelector("[data-quote-draft]");
    const contact = "office@decoflair.ro";
    const fileName = "Cerere-oferta-DecoFlairHub.pdf";
    const column = form.querySelector("[data-column]");
    let objectURL = "";
    let draftURL = "";
    let file;
    let pdfLibrary;
    function addAccessoryGroup(select, models, label) {
      const group = document.createElement("optgroup");
      group.label = label;
      for (const model of models) group.append(new Option(`${model.code || model.id} · ${model.label}`, model.id));
      select.append(group);
    }
    for (const select of [fields.base, fields.capital]) {
      addOption(select, "", "Fără");
      addOption(select, "consultant", "Aleg împreună cu un consultant");
    }
    addAccessoryGroup(fields.base, data.baze, "Modele de bază");
    addAccessoryGroup(fields.base, data.capiteluri, "Coduri de capitel pentru bază · de confirmat");
    addAccessoryGroup(fields.capital, data.capiteluri, "Coduri de capitel");

    function updatePreview() {
      const model = data[fields.kind.value].find(row => row.id === fields.model.value);
      preview.hidden = !model;
      if (!model) return;
      const image = preview.querySelector("img");
      image.hidden = !model.image;
      if (model.image) { image.src = model.image; image.alt = model.label; padHeight(image); }
      preview.querySelector("a").href = offline ? offline.route(model.path) : new URL(model.path.slice(1), scriptRoot);
    }

    function populate() {
      const selected = fields.model.value;
      const term = stringKey(search.value.trim());
      fields.model.replaceChildren();
      addOption(fields.model, "", "Alege modelul");
      const models = data[fields.kind.value].filter(model => stringKey(`${model.code} ${model.label}`).includes(term));
      const groups = new Map();
      for (const model of models) {
        let parent = fields.model;
        if (model.category) {
          if (!groups.has(model.category)) {
            const group = document.createElement("optgroup");
            group.label = model.category;
            fields.model.append(group);
            groups.set(model.category, group);
          }
          parent = groups.get(model.category);
        }
        parent.append(new Option(`${model.code} · ${model.label}`, model.id));
      }
      if (models.some(model => model.id === selected)) fields.model.value = selected;
      else fields.model.value = "";
      updatePreview();
    }

    function changeKind() {
      const isColumn = fields.kind.value === "coloane";
      column.hidden = column.disabled = !isColumn;
      document.querySelector("[data-column-guide]").hidden = !isColumn;
      document.querySelector("[data-arch-guide]").hidden = isColumn;
      const labelX = form.querySelector("[data-x-label]");
      const labelY = form.querySelector("[data-y-label]");
      labelX.firstChild.textContent = isColumn ? "Dimensiunea X (mm)" : "Lățimea la bază X (mm)";
      labelY.firstChild.textContent = isColumn ? "Înălțimea zonei de acoperit Y (mm)" : "Înălțimea arcadei Y (mm)";
      search.value = "";
      populate();
    }
    function invalidate() {
      if (objectURL) URL.revokeObjectURL(objectURL);
      if (draftURL) URL.revokeObjectURL(draftURL);
      objectURL = "";
      draftURL = "";
      file = undefined;
      actions.hidden = true;
      status.textContent = "";
    }
    form.addEventListener("input", invalidate);
    fields.kind.addEventListener("change", changeKind);
    search.addEventListener("input", populate);
    fields.model.addEventListener("change", updatePreview);
    changeKind();

    function encodeBytes(bytes) {
      let raw = "";
      for (let i = 0; i < bytes.length; i += 8192) raw += String.fromCharCode(...bytes.subarray(i, i + 8192));
      return btoa(raw);
    }

    function loadPdfLibrary() {
      if (!pdfLibrary) {
        pdfLibrary = new Promise((resolve, reject) => {
          const script = document.createElement("script");
          script.src = resource("assets/jspdf.umd.min.js");
          script.onload = resolve;
          script.onerror = () => { pdfLibrary = null; script.remove(); reject(new Error("PDF library unavailable")); };
          document.head.append(script);
        });
      }
      return pdfLibrary;
    }

    async function buildPdf(lines, isColumn) {
      const [response] = await Promise.all([fetch(resource("assets/cerere-regular.ttf")), loadPdfLibrary()]);
      if (!response.ok) throw new Error("Font unavailable");
      const doc = new window.jspdf.jsPDF({ unit: "mm", format: "a4" });
      const font = new Uint8Array(await response.arrayBuffer());
      doc.addFileToVFS("Cerere.ttf", encodeBytes(font));
      doc.addFont("Cerere.ttf", "Cerere", "normal");
      doc.setFont("Cerere");
      doc.setTextColor("#23374B");
      doc.setFillColor("#EEE3E0");
      doc.rect(0, 0, 210, 45, "F");
      doc.setFontSize(12);
      doc.text("Deco&Flair Hub · decoflairhub.ro", 20, 17);
      doc.setFontSize(24);
      doc.text("Cerere de ofertă", 20, 33);
      doc.setFontSize(11);
      let y = 60;
      for (const line of lines) {
        const wrapped = doc.splitTextToSize(line, 170);
        doc.text(wrapped, 20, y);
        y += wrapped.length * 5 + 2;
      }
      doc.text(isColumn ? "X: dimensiunea stâlpului. Y: înălțimea zonei acoperite." :
        "X: lățimea la bază. Y: înălțimea arcadei, maximum X ÷ 2.", 20, y + 6);
      doc.text(`Contact ofertare: ${contact}`, 20, 280);
      return doc.output("blob");
    }

    async function mailDraft(attachment, subject, body) {
      const boundary = "DFH-" + crypto.randomUUID();
      const encode = input => encodeBytes(new TextEncoder().encode(input));
      const mimeLines = value => value.match(/.{1,76}/g).join("\r\n");
      const pdfContent = mimeLines(encodeBytes(new Uint8Array(await attachment.arrayBuffer())));
      return new Blob([
        `To: ${contact}\r\nSubject: =?UTF-8?B?${encode(subject)}?=\r\nX-Unsent: 1\r\nMIME-Version: 1.0\r\n`,
        `Content-Type: multipart/mixed; boundary="${boundary}"\r\n\r\n--${boundary}\r\n`,
        `Content-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n${mimeLines(encode(body))}\r\n`,
        `--${boundary}\r\nContent-Type: application/pdf\r\nContent-Disposition: attachment; filename="${fileName}"\r\n`,
        `Content-Transfer-Encoding: base64\r\n\r\n${pdfContent}\r\n--${boundary}--\r\n`,
      ], { type: "message/rfc822" });
    }

    form.addEventListener("submit", async event => {
      event.preventDefault();
      const model = data[fields.kind.value].find(row => row.id === fields.model.value);
      if (!model) return;
      invalidate();
      const isColumn = fields.kind.value === "coloane";
      if (!isColumn && fields.y.valueAsNumber > fields.x.valueAsNumber / 2) {
        status.textContent = "Pentru o arcadă, Y trebuie să fie cel mult jumătate din X.";
        fields.y.focus();
        return;
      }
      const lines = [
        `Produs: ${isColumn ? "Coloană / stâlp decorativ" : "Arcadă"}`,
        `Model: ${model.label} | Cod: ${model.code}`,
        `Cantitate: ${fields.quantity.value} buc.`,
        `X: ${fields.x.value} mm | Y: ${fields.y.value} mm`,
        ...(isColumn ? [`Măsurare X: ${fields.measure.value} | Finisaj: ${fields.finish.value}`,
          `Bază: ${fields.base.selectedOptions[0].text}`, `Capitel: ${fields.capital.selectedOptions[0].text}`] : []),
        `Client: ${fields.customer.value.trim()}`, `E-mail: ${fields.email.value.trim()}`,
        ...(fields.phone.value ? [`Telefon: ${fields.phone.value.trim()}`] : []),
        ...(fields.notes.value ? [`Observații: ${fields.notes.value.trim()}`] : []),
      ];
      const button = form.querySelector('button[type="submit"]');
      button.disabled = true;
      status.textContent = "Se pregătește PDF-ul…";
      try {
        const blob = await buildPdf(lines, isColumn);
        const subject = "Cerere de ofertă Deco&Flair Hub – " + model.code;
        const body = "Bună ziua,\n\nVă rog să evaluați cererea de ofertă din PDF-ul atașat.\n\nMulțumesc.";
        const message = await mailDraft(blob, subject, body);
        if (!status.textContent) return;
        file = new File([blob], fileName, { type: "application/pdf" });
        objectURL = URL.createObjectURL(file);
        pdf.href = objectURL;
        email.href = `mailto:${contact}?subject=${enc(subject)}&body=${enc(body)}`;
        draftURL = URL.createObjectURL(message);
        draft.href = draftURL;
        share.hidden = !navigator.canShare?.({ files: [file] });
        actions.hidden = false;
        status.textContent = "PDF pregătit. Descarcă-l și atașează-l la e-mail sau folosește partajarea dispozitivului.";
      } catch {
        status.textContent = "PDF-ul nu s-a putut genera. Încearcă din nou.";
      } finally {
        button.disabled = false;
      }
    });
    share.addEventListener("click", async () => {
      if (!file) return;
      try {
        await navigator.share({ files: [file], title: "Cerere de ofertă Deco&Flair Hub",
          text: `Destinatar: ${contact}` });
      } catch (error) {
        if (error.name !== "AbortError") status.textContent = "Folosește descărcarea PDF și atașarea la e-mail.";
      }
    });
  }

  fetch(resource("date-proiecte.json"))
    .then(response => { if (!response.ok) throw new Error("Catalog unavailable"); return response.json(); })
    .then(data => {
      setupMaterials(data, "exterior");
      setupMaterials(data, "interior");
      setupQuote(data);
    }).catch(() => {
      document.querySelectorAll("[data-results], [data-quote-status]").forEach(node => {
        node.textContent = "Datele de produs nu s-au încărcat. Reîncarcă pagina.";
      });
    });
})();
