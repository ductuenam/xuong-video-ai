import React from 'react';

// Bộ biểu tượng nét đơn giản, tự vẽ trên lưới 24x24 (không dùng thư viện ngoài).
// Thêm biểu tượng: thêm một dòng ở đây; scripts/lap_bang.py tự đọc danh sách tên từ tệp này.
const VE: Record<string, string> = {
  'dau-cham': 'M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8',
  'tich': 'M4 13l5 5L20 6',
  'sao': 'M12 3l2.6 6 6.4.6-4.8 4.3 1.4 6.4L12 17l-5.6 3.3 1.4-6.4L3 9.6 9.4 9z',
  'nguoi': 'M12 4a4 4 0 1 0 0 8a4 4 0 1 0 0-8M4 21c0-4 3.5-6 8-6s8 2 8 6',
  'tin-nhan': 'M4 5h16v11H10l-5 4v-4H4z',
  'tai-lieu': 'M6 3h8l4 4v14H6zM9 11h6M9 15h6',
  'anh': 'M3 5h18v14H3zM3 16l5-5 4 4 3-3 6 5M16 8.5h.01',
  'may-quay': 'M3 7h12v10H3zM15 11l6-3v8l-6-3',
  'micro': 'M12 3a3 3 0 0 0-3 3v5a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3M6 11a6 6 0 0 0 12 0M12 17v4M9 21h6',
  'bong-den': 'M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9V16h7v-2.1A6 6 0 0 0 12 3',
  'dong-ho': 'M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18M12 7v5l3 2',
  'lich': 'M4 6h16v14H4zM4 10h16M8 3v5M16 3v5',
  'tang-truong': 'M3 18l6-6 4 4 8-9M15 7h6v6',
  'tien': 'M3 7h18v10H3zM12 9.5a2.5 2.5 0 1 0 0 5a2.5 2.5 0 1 0 0-5',
  'trai-tim': 'M12 20S4 15 4 9.5A4 4 0 0 1 12 8a4 4 0 0 1 8 1.5C20 15 12 20 12 20',
  'nha': 'M3 12l9-8 9 8M6 10v10h12V10',
  'tim-kiem': 'M10.5 4a6.5 6.5 0 1 0 0 13a6.5 6.5 0 1 0 0-13M15.5 15.5L21 21',
  'but': 'M4 20l1-5L16 4l4 4L9 19z',
  'phat': 'M7 4l13 8-13 8z',
  'canh-bao': 'M12 4l9 16H3zM12 10v5M12 17.5h.01',
};

export const BieuTuong: React.FC<{ten: string; co: number; mau: string; net?: number}> = ({ten, co, mau, net = 2}) => (
  <svg width={co} height={co} viewBox="0 0 24 24" fill="none" stroke={mau} strokeWidth={net} strokeLinecap="round" strokeLinejoin="round" style={{flexShrink: 0}}>
    <path d={VE[ten] ?? VE['dau-cham']} />
  </svg>
);
