import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {MAU, PHONG, ease, tien} from '../kieu';
import {BieuTuong} from './BieuTuong';

// Số đếm tăng dần (ví dụ "100 giờ"), chữ rất lớn.
export const SoDem: React.FC<{x?: number; y: number; w?: number; tu_giay?: number; so: number; dai?: number; co?: number; mau?: string; hau_to?: string; bong?: boolean}> = ({x = 0, y, w = 1080, tu_giay = 0, so, dai = 1.4, co = 360, mau = '#fff', hau_to, bong}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = tien(f, Math.round(tu_giay * fps), Math.round(dai * fps), ease.ra);
  const v = Math.round(so * p);
  const vao = tien(f, 0, 10);
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, textAlign: 'center', lineHeight: 1.3, opacity: vao}}>
      <span style={{fontFamily: PHONG.sans, fontWeight: 900, fontSize: co, letterSpacing: '-0.05em', color: mau, fontVariantNumeric: 'tabular-nums', textShadow: bong ? '0 3px 18px rgba(0,0,0,0.55)' : undefined}}>{v.toLocaleString('vi-VN')}</span>
      {hau_to && <span style={{fontFamily: PHONG.serif, fontStyle: 'italic', fontWeight: 500, fontSize: co * 0.34, color: mau, marginLeft: 20}}>{hau_to}</span>}
    </div>
  );
};

// Cột tăng trưởng + mũi tên đi lên (minh họa "phát triển công việc").
export const BieuDoCot: React.FC<{x: number; y: number; w: number; h: number; cot?: number[]; mau?: string}> = ({x, y, w, h, cot = [0.3, 0.48, 0.7, 0.95], mau = MAU.luc}) => {
  const f = useCurrentFrame();
  const gap = 22;
  const cw = (w - gap * (cot.length - 1)) / cot.length;
  const mui = tien(f, 22, 26, ease.qua);
  const pts = cot.map((c, i) => [i * (cw + gap) + cw / 2, h - c * h - 28] as const);
  const path = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0]} ${p[1]}`).join(' ');
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, height: h}}>
      {cot.map((c, i) => {
        const p = spring({frame: f - i * 5, fps: 30, config: {damping: 14, stiffness: 110}});
        return <div key={i} style={{position: 'absolute', left: i * (cw + gap), bottom: 0, width: cw, height: c * h * p, borderRadius: 12, background: `linear-gradient(180deg, ${mau} 0%, #8FD0AE 100%)`, opacity: 0.55 + 0.45 * (i / cot.length)}} />;
      })}
      <svg width={w} height={h} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        <path d={path} fill="none" stroke={mau} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - mui} />
      </svg>
      <div style={{position: 'absolute', left: pts[pts.length - 1][0] - 28, top: pts[pts.length - 1][1] - 28, opacity: mui > 0.98 ? 1 : 0, transform: `scale(${tien(f, 48, 12, ease.nay)})`}}>
        <BieuTuong ten="TrendingUp" co={56} nen="luc" vao={false} />
      </div>
    </div>
  );
};

// Chồng đồng xu vàng rơi xuống (minh họa "tốn hàng trăm đô").
export const CotXu: React.FC<{x: number; y: number; chong?: number[]; co?: number}> = ({x, y, chong = [3, 5, 7], co = 100}) => {
  const f = useCurrentFrame();
  let n = 0;
  return (
    <div style={{position: 'absolute', left: x, top: y, width: chong.length * (co + 24), height: co * 5}}>
      {chong.map((c, j) =>
        Array.from({length: c}).map((_, i) => {
          const t = n++;
          const p = tien(f, t * 2, 14, ease.nay);
          return (
            <div key={`${j}-${i}`} style={{position: 'absolute', left: j * (co + 24), bottom: i * co * 0.22 - (1 - p) * 280, width: co, height: co * 0.42, opacity: Math.min(1, p * 3)}}>
              <div style={{position: 'absolute', inset: 0, top: co * 0.1, borderRadius: '50%', background: '#C98A12'}} />
              <div style={{position: 'absolute', inset: 0, bottom: co * 0.1, borderRadius: '50%', background: `radial-gradient(ellipse at 40% 30%, #FFE08A, ${MAU.vang})`, border: '2px solid #E0A020'}} />
            </div>
          );
        }),
      )}
    </div>
  );
};

// Quả cầu bóng nhiều màu (nền cảnh mở đầu), xoay chậm.
export const QuaCau: React.FC<{x: number; y: number; r?: number}> = ({x, y, r = 300}) => {
  const f = useCurrentFrame();
  const p = tien(f, 0, 24, ease.nay);
  return (
    <div style={{position: 'absolute', left: x - r, top: y - r, width: r * 2, height: r * 2, transform: `scale(${p}) rotate(${f * 1.2}deg)`}}>
      <div style={{position: 'absolute', inset: 0, borderRadius: '50%', background: 'conic-gradient(from 0deg, #6E4BFF, #28E0C4, #FF8AD8, #FFC46B, #6E4BFF)', filter: 'blur(2px)', boxShadow: '0 60px 120px rgba(8,10,60,0.55)'}} />
      <div style={{position: 'absolute', inset: r * 0.12, borderRadius: '50%', background: 'radial-gradient(circle at 32% 28%, rgba(255,255,255,0.9) 0%, rgba(255,255,255,0.0) 34%), radial-gradient(circle at 50% 50%, rgba(20,30,120,0.0) 55%, rgba(10,10,60,0.55) 100%)'}} />
    </div>
  );
};

// Thanh nhịp âm thanh nhảy theo nhịp (minh họa "âm thanh khớp từng nhịp").
export const SongAm: React.FC<{x: number; y: number; w: number; h: number; mau?: string; nhip?: number}> = ({x, y, w, h, mau = MAU.cam, nhip = 15}) => {
  const f = useCurrentFrame();
  const n = 28;
  const vao = tien(f, 0, 14);
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, height: h, display: 'flex', alignItems: 'center', gap: 8, opacity: vao}}>
      {Array.from({length: n}).map((_, i) => {
        const bt = Math.abs(Math.sin((f + i * 3) / (nhip / 3.14))) * 0.6 + Math.abs(Math.sin(i * 1.7 + f / 9)) * 0.4;
        return <div key={i} style={{flex: 1, height: Math.max(8, bt * h), borderRadius: 6, background: mau}} />;
      })}
    </div>
  );
};
