import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {PHONG, tien, ease} from '../kieu';

export type PhuDeDongProps = {
  dong: string[];       // 1-2 dòng ngắn, đúng lời đã duyệt
  x?: number; y?: number; w?: number;
  co?: number;
};

// Phụ đề ngắn đặt một vị trí cố định (mặc định trên vùng áo tối, tránh cạnh dưới và cạnh phải nơi có nút của ứng dụng).
// Không hộp nền; chữ trắng đổ bóng. Hiện nhanh ~4 khung, lớp tự mờ ra ở cuối (xem `thoat` của lớp).
export const PhuDeDong: React.FC<PhuDeDongProps> = ({dong, x = 130, y = 1380, w = 800, co = 54}) => {
  const f = useCurrentFrame();
  useVideoConfig();
  const p = tien(f, 0, 5, ease.ra);
  return (
    <div
      style={{
        position: 'absolute', left: x, top: y, width: w, textAlign: 'center', opacity: p, transform: `translateY(${(1 - p) * 10}px)`,
        fontFamily: PHONG.sans, fontWeight: 700, fontSize: co, lineHeight: 1.3, color: '#FFFFFF', letterSpacing: '-0.01em',
        textShadow: '0 2px 14px rgba(0,0,0,0.65), 0 1px 3px rgba(0,0,0,0.75)',
      }}
    >
      {dong.map((d, i) => <div key={i} style={{whiteSpace: 'nowrap'}}>{d}</div>)}
    </div>
  );
};
