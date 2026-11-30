export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  if (req.method === 'OPTIONS') {
    return res.status(200).end();
  }

  // Chấp nhận cả GET và POST để các dịch vụ Cron Đám Mây gọi được dễ dàng
  if (req.method !== 'POST' && req.method !== 'GET') {
    return res.status(405).json({ error: 'Chỉ chấp nhận phương thức GET hoặc POST' });
  }

  const token = process.env.GH_PAT;
  if (!token) {
    return res.status(500).json({ error: 'Thiếu mã GH_PAT trên Vercel!' });
  }

  const owner = 'truonghoangtrivn-hash';
  const repo = 'sgn-flight-status';
  const workflow_id = 'scrape.yml';

  try {
    const ghResponse = await fetch(`https://api.github.com/repos/${owner}/${repo}/actions/workflows/${workflow_id}/dispatches`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Accept': 'application/vnd.github.v3+json',
        'Content-Type': 'application/json',
        'User-Agent': 'vna-flight-tracker'
      },
      body: JSON.stringify({
        ref: 'main',
        inputs: {
          mode: 'status_only'
        }
      })
    });

    if (ghResponse.ok || ghResponse.status === 204) {
      return res.status(200).json({ success: true, message: 'Đã kích hoạt cập nhật trạng thái STATUS thành công!' });
    } else {
      const errText = await ghResponse.text();
      return res.status(ghResponse.status).json({ error: errText });
    }
  } catch (err) {
    return res.status(500).json({ error: err.message });
  }
}
