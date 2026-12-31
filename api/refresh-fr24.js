export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  res.setHeader('Cache-Control', 'no-store, no-cache, must-revalidate, proxy-revalidate');

  if (req.method === 'OPTIONS') {
    return res.status(200).end();
  }

  if (req.method !== 'POST' && req.method !== 'GET') {
    return res.status(405).json({ error: 'Chỉ chấp nhận phương thức GET hoặc POST' });
  }

  const token = process.env.GH_PAT;
  if (!token) {
    return res.status(500).json({ error: 'Thiếu mã GH_PAT trên Vercel!' });
  }

  const owner = 'truonghoangtrivn-hash';
  const repo = 'sgn-flight-status';
  const workflow_id = 'fr24-live.yml';
  const ghHeaders = {
    'Authorization': `Bearer ${token}`,
    'Accept': 'application/vnd.github.v3+json',
    'Content-Type': 'application/json',
    'User-Agent': 'vna-flight-tracker'
  };

  try {
    // Cổng gác: kiểm tra hàng đợi luồng FR24 trước khi kích hoạt mới
    const now = Date.now();
    const runsRes = await fetch(
      `https://api.github.com/repos/${owner}/${repo}/actions/workflows/${workflow_id}/runs?per_page=3&_t=${now}`,
      { headers: ghHeaders, cache: 'no-store' }
    );

    if (runsRes.ok) {
      const runsData = await runsRes.json();
      const runs = Array.isArray(runsData.workflow_runs) ? runsData.workflow_runs : [];
      const activeStates = ['queued', 'in_progress', 'waiting', 'requested', 'pending'];

      const activeRun = runs.find(r =>
        activeStates.includes(r.status) &&
        (now - new Date(r.created_at).getTime() < 5 * 60 * 1000)
      );

      if (activeRun) {
        return res.status(200).json({
          success: true,
          skipped: true,
          reason: 'Tiến trình Flightradar24 đang chạy hoặc xếp hàng',
          run_status: activeRun.status
        });
      }

      const latest = runs[0];
      if (latest && latest.status === 'completed' && latest.conclusion === 'success') {
        const elapsedMs = now - new Date(latest.updated_at).getTime();
        if (elapsedMs < 35000) {
          return res.status(200).json({
            success: true,
            skipped: true,
            reason: `Dữ liệu FR24 vừa cập nhật cách đây ${Math.round(elapsedMs / 1000)} giây`
          });
        }
      }
    }

    // Kích hoạt luồng độc lập fr24-live.yml (không gửi inputs)
    const ghResponse = await fetch(
      `https://api.github.com/repos/${owner}/${repo}/actions/workflows/${workflow_id}/dispatches`,
      {
        method: 'POST',
        headers: ghHeaders,
        body: JSON.stringify({
          ref: 'main'
        })
      }
    );

    if (ghResponse.ok || ghResponse.status === 204) {
      return res.status(200).json({
        success: true,
        skipped: false,
        message: 'Đã kích hoạt cập nhật Flightradar24 siêu tốc thành công!'
      });
    } else {
      const errText = await ghResponse.text();
      return res.status(ghResponse.status).json({ error: errText });
    }
  } catch (err) {
    return res.status(500).json({ error: err.message });
  }
}
