// Chụp ảnh lỗi có khoanh đỏ + ghi chú đỏ, chạy bằng mcp__playwright__browser_run_code_unsafe.
// Cách dùng: copy toàn bộ hàm dưới đây vào tham số `code`, chỉ sửa khối CẤU HÌNH.
async (page) => {
  // ===== CẤU HÌNH =====
  const OUT = '<testlog_dir>/<Nhóm>/Screenshots/<Tên menu>/<Testcase_ID>.png'; // đường dẫn tuyệt đối, dấu /
  const MARKS = [
    // Khoanh theo phần tử (Playwright selector: css, text=..., role=..., xpath=...):
    { selector: 'text=Lưu thành công', note: 'Lỗi: ... — Mong đợi (SRS): ...' },
    // Hoặc khoanh theo toạ độ viewport (px) khi không bắt được selector:
    // { box: { x: 100, y: 200, width: 300, height: 40 }, note: '...' },
  ];
  const PAD = 6;           // nới khung ra ngoài phần tử (px)
  const FULL_PAGE = false; // true = chụp cả trang (khung vẫn đúng vị trí)
  // ====================

  // Cuộn tới phần tử đầu tiên để vùng lỗi nằm trong khung hình
  const first = MARKS.find(m => m.selector);
  if (first) await page.locator(first.selector).first().scrollIntoViewIfNeeded().catch(() => {});

  const boxes = [];
  for (const m of MARKS) {
    let b = m.box;
    if (!b && m.selector) b = await page.locator(m.selector).first().boundingBox().catch(() => null);
    if (!b) throw new Error('Không tìm thấy vùng cần khoanh: ' + (m.selector || JSON.stringify(m)));
    const x = Math.max(2, b.x - PAD), y = Math.max(2, b.y - PAD);
    boxes.push({ x, y, w: b.x + b.width + PAD - x, h: b.y + b.height + PAD - y, note: m.note || '' });
  }

  await page.evaluate(({ boxes, numbered }) => {
    const RED = '#e00000';
    const root = document.createElement('div');
    root.id = '__bug_overlay__';
    // absolute theo toạ độ tài liệu để đúng cả khi chụp full page
    root.style.cssText = 'position:absolute;left:0;top:0;width:0;height:0;z-index:2147483647;pointer-events:none;';
    document.body.appendChild(root);
    const sx = window.scrollX, sy = window.scrollY, vw = document.documentElement.clientWidth, vh = document.documentElement.clientHeight;
    const placed = [];
    boxes.forEach((b, i) => {
      const r = document.createElement('div');
      r.style.cssText = `position:absolute;left:${b.x + sx}px;top:${b.y + sy}px;width:${b.w}px;height:${b.h}px;` +
        `border:3px solid ${RED};border-radius:4px;box-sizing:border-box;`;
      root.appendChild(r);
      if (!b.note) return;
      const n = document.createElement('div');
      n.textContent = (numbered ? `(${i + 1}) ` : '') + b.note;
      n.style.cssText = `position:absolute;width:max-content;max-width:${Math.min(460, vw - 20)}px;padding:4px 8px;` +
        `background:rgba(255,255,255,.95);border:2px solid ${RED};border-radius:4px;color:${RED};` +
        `font:bold 14px/1.35 Arial,sans-serif;white-space:pre-wrap;box-shadow:0 2px 6px rgba(0,0,0,.25);`;
      root.appendChild(n);
      const nw = n.offsetWidth, nh = n.offsetHeight;
      // Ưu tiên đặt ghi chú bên dưới khung, hết chỗ thì lên trên, rồi sang phải
      let left = Math.max(10, Math.min(b.x, vw - nw - 10));
      let top = b.y + b.h + 6;
      if (top + nh > vh - 6) top = b.y - nh - 6;
      if (top < 6) { top = Math.max(6, b.y); left = Math.min(b.x + b.w + 8, vw - nw - 10); }
      // Tránh chồng lên ghi chú trước
      for (const p of placed) if (left < p.l + p.w && left + nw > p.l && top < p.t + p.h && top + nh > p.t) top = p.t + p.h + 4;
      placed.push({ l: left, t: top, w: nw, h: nh });
      n.style.left = (left + sx) + 'px';
      n.style.top = (top + sy) + 'px';
    });
  }, { boxes, numbered: boxes.length > 1 });

  try {
    await page.screenshot({ path: OUT, fullPage: FULL_PAGE });
  } finally {
    await page.evaluate(() => document.getElementById('__bug_overlay__')?.remove());
  }
  return 'Đã lưu ' + OUT;
}
