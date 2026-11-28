const _K = "VNA_SGN_CORE_PROXY_2026";
const _H = "3e1a052d30203a0a0c1b1d36792023313f3d7f041c23222b25772d3c233c3b2c0d3b37293c233a352c2b21317c32213f2b7f2b273c3c3a20263a2f21367b36262a2330373726383230333126337c312226";

function _u() {
  let s = "";
  for (let i = 0; i < _H.length; i += 2) {
    const b = parseInt(_H.substr(i, 2), 16);
    s += String.fromCharCode(b ^ _K.charCodeAt((i / 2) % _K.length));
  }
  return s;
}

const _B = [
  Buffer.from("ZGFpbHlfc2NoZWR1bGVz", "base64").toString("utf-8"),
  Buffer.from("ZnIyNF9ldGFz", "base64").toString("utf-8"),
  Buffer.from("bGl2ZV9zdGF0dXNlcw==", "base64").toString("utf-8")
];

export default async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store, no-cache, must-revalidate, proxy-revalidate");
  const { d1, d2 } = req.query || {};
  if (!d1 || !/^\d{4}-\d{2}-\d{2}$/.test(d1)) {
    return res.status(400).json({ e: 1 });
  }
  const nd = (d2 && /^\d{4}-\d{2}-\d{2}$/.test(d2)) ? d2 : d1;
  const base = _u();

  try {
    const urls = [
      `${base}/${_B[0]}/${d1}.json`,
      `${base}/${_B[0]}/${nd}.json`,
      `${base}/${_B[1]}/${d1}.json`,
      `${base}/${_B[1]}/${nd}.json`,
      `${base}/${_B[2]}/${d1}.json`,
      `${base}/${_B[2]}/${nd}.json`
    ];

    const responses = await Promise.all(urls.map(u => fetch(u).then(r => r.ok ? r.json() : null).catch(() => null)));

    return res.status(200).json({
      a1: (responses[0] && Array.isArray(responses[0].flights)) ? responses[0].flights : [],
      a2: (responses[1] && Array.isArray(responses[1].flights)) ? responses[1].flights : [],
      b1: responses[2] || {},
      b2: responses[3] || {},
      c1: responses[4] || {},
      c2: responses[5] || {}
    });
  } catch (err) {
    return res.status(500).json({ e: 2 });
  }
}
