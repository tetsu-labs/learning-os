// Pure dictionary helpers shared by the service worker, settings and tests.
(function (root) {
  const domains = ["ccna", "aws", "linux", "it", "fe", "other"];
  const normalize = value => String(value ?? "").normalize("NFKC").trim().replace(/\s+/g, " ").toLowerCase();
  function cleanTerm(value) {
    return String(value ?? "").normalize("NFKC").trim().replace(/(?:とは(?:何か|何ですか)?|の意味は)[?？。]?$/, "").trim();
  }
  function validTerm(value) {
    const t = cleanTerm(value);
    return t.length > 0 && t.length <= 100 && !/[\r\n?？。！？]/.test(t) && !t.includes("://");
  }
  // Anki export may quote fields containing tabs, quotes or newlines.
  function parseDelimited(text, delimiter = "\t") {
    if (![",", "\t"].includes(delimiter)) throw Error("区切り文字が不正です");
    text = String(text).replace(/^\uFEFF/, "");
    const rows = []; let row = [], value = "", quoted = false;
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (quoted) {
        if (c === '"' && text[i+1] === '"') { value += '"'; i++; }
        else if (c === '"') quoted = false;
        else value += c;
      } else if (c === '"' && value === "") quoted = true;
      else if (c === delimiter) { row.push(value); value = ""; }
      else if (c === "\n" || c === "\r") {
        if (c === "\r" && text[i+1] === "\n") i++;
        row.push(value); rows.push(row); row = []; value = "";
      } else value += c;
    }
    if (quoted) throw Error("閉じられていない引用符があります");
    if (row.length || value) { row.push(value); rows.push(row); }
    return rows;
  }
  function aliases(term) {
    const t = cleanTerm(term), result = new Set([normalize(t)]);
    // ABC (expanded name), including suffixes like OSI (...) Model.
    const m = t.match(/^([A-Za-z0-9][A-Za-z0-9-]{0,14})\s*\(([^()]+)\)(?:\s+([\w -]+))?$/);
    if (m && /^[A-Za-z0-9 /-]+$/.test(m[2])) {
      result.add(normalize(m[1]));
      result.add(normalize(m[2]));
      if (m[3]) result.add(normalize(m[1]+" "+m[3]));
    }
    // AWS brand prefix; avoid guessing aliases for arbitrary question fronts.
    if (/^(Amazon|AWS)\s+\S/i.test(t)) result.add(normalize(t.replace(/^(Amazon|AWS)\s+/i,"")));
    return [...result].filter(Boolean);
  }
  function entriesFromText(text, domain, plain, delimiter = "\t") {
    if (!domains.includes(domain)) throw Error("分野を選択してください");
    const entries = []; let skipped = 0;
    for (const row of parseDelimited(text, delimiter)) {
      if (!row[0]?.trim() || row[0].startsWith("#")) continue;
      if (["front", "term", "word", "表", "見出し"].includes(normalize(row[0])) && ["back","meaning","definition","裏","意味","定義"].includes(normalize(row[1]))) continue;
      const term = cleanTerm(plain(row[0])), definition = plain(row[1] || "").trim();
      // Non-definition Q&A is still available in Anki; don't invent its term.
      if (!validTerm(term) || !definition || row.length < 2) { skipped++; continue; }
      entries.push({term, definition:definition.slice(0,2500), domain, source:"anki"});
    }
    return {entries, skipped};
  }
  function merge(existing, incoming) {
    const map = new Map(existing.map(e=>[e.domain+"|"+normalize(e.term), e]));
    let added=0, replaced=0, skipped=0;
    for (const e of incoming) {
      const key=e.domain+"|"+normalize(e.term), old=map.get(key);
      if (!old) { map.set(key,e); added++; }
      else if (old.source==="ai" && e.source==="anki") {map.set(key,e);replaced++;}
      else skipped++;
    }
    return {entries:[...map.values()], added, replaced, skipped};
  }
  function lookup(entries, term, domain) {
    const key=normalize(cleanTerm(term));
    const matches=entries.filter(e=>aliases(e.term).includes(key));
    return matches.sort((a,b)=>
      Number(b.domain===domain)-Number(a.domain===domain) ||
      Number(b.source==="anki")-Number(a.source==="anki") ||
      Number(normalize(b.term)===key)-Number(normalize(a.term)===key)
    ).slice(0,5);
  }
  function lookupDomain(entries, term, domain) {
    return lookup(entries.filter(e=>e.domain===domain || e.domain==="it"),term,domain);
  }
  function domainForFile(filename) {
    const f=String(filename).toLowerCase();
    if(f.includes("ccna"))return "ccna";
    if(f.includes("aws")||f.includes("saa"))return "aws";
    if(f.includes("linux"))return "linux";
    if(f.includes("it技術英語"))return "it";
    return null;
  }
  const api={domainForFile,domains,normalize,cleanTerm,validTerm,parseDelimited,aliases,entriesFromText,merge,lookup,lookupDomain};
  if (typeof module!=="undefined") module.exports=api;
  root.Glossary=api;
})(globalThis);
