import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {MAU, PHONG, W, H, ease, tien} from '../kieu';
import {BieuTuong} from './BieuTuong';

export type Nut = {
  id: string; x: number; y: number; w: number; h: number;
  loai?: 'bieu-tuong' | 'hop' | 'the-den' | 'chu';
  bieu_tuong?: string; nen?: string; nhan?: string; phu?: string;
  ma?: string; tieu?: string; mo_ta?: string;
  nhan_ben?: 'duoi' | 'phai';   // vị trí nhãn của loai bieu-tuong
  co_nhan?: number;             // cỡ chữ nhãn (px, khung 1080); mặc định 30 (dưới) / 38 (bên phải)
  bong?: boolean;               // đổ bóng chữ nhãn khi sơ đồ đặt trực tiếp lên video (cần toi: true)
  tu?: number;                  // giây (trong lớp) nút bắt đầu hiện
  mo?: number;                  // độ mờ cuối (để làm mờ nút "không dùng")
  sang?: boolean;               // đang được nhấn: viền/nhãn đỏ
  khung_chon?: boolean;         // khung chọn 4 góc xanh
};
export type Noi = {
  tu: string; den: string;
  tu_canh?: 'tren' | 'duoi' | 'trai' | 'phai'; den_canh?: 'tren' | 'duoi' | 'trai' | 'phai';
  tu_giay?: number; dai?: number; mau?: string; net?: 'lien' | 'dut'; cham?: boolean; day?: number; cong?: number;
};
export type SoDoProps = {nut: Nut[]; noi: Noi[]; toi?: boolean};

const diem = (n: Nut, c: string): [number, number, number, number] => {
  const cx = n.x + n.w / 2, cy = n.y + n.h / 2;
  if (c === 'tren') return [cx, n.y, 0, -1];
  if (c === 'duoi') return [cx, n.y + n.h, 0, 1];
  if (c === 'trai') return [n.x, cy, -1, 0];
  return [n.x + n.w, cy, 1, 0];
};
const bez = (p: number[], t: number): [number, number] => {
  const u = 1 - t;
  return [
    u * u * u * p[0] + 3 * u * u * t * p[2] + 3 * u * t * t * p[4] + t * t * t * p[6],
    u * u * u * p[1] + 3 * u * u * t * p[3] + 3 * u * t * t * p[5] + t * t * t * p[7],
  ];
};

const Canh: React.FC<{e: Noi; a: Nut; b: Nut; i: number}> = ({e, a, b, i}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const [x1, y1, nx1, ny1] = diem(a, e.tu_canh ?? 'phai');
  const [x2, y2, nx2, ny2] = diem(b, e.den_canh ?? 'trai');
  const k = e.cong ?? Math.max(50, Math.hypot(x2 - x1, y2 - y1) * 0.45);
  const P = [x1, y1, x1 + nx1 * k, y1 + ny1 * k, x2 + nx2 * k, y2 + ny2 * k, x2, y2];
  const d = `M${P[0]} ${P[1]} C${P[2]} ${P[3]} ${P[4]} ${P[5]} ${P[6]} ${P[7]}`;
  const bd = Math.round((e.tu_giay ?? 0) * fps);
  const p = tien(f, bd, Math.round((e.dai ?? 0.7) * fps), ease.qua);
  if (f < bd) return null;
  const mau = e.mau ?? MAU.cam;
  const day = e.day ?? 3;
  const chay = ((f - bd) % 48) / 48;
  const [dx, dy] = bez(P, chay);
  const dut = e.net === 'dut';
  const id = `m${i}`;
  return (
    <g>
      <defs>
        <mask id={id} maskUnits="userSpaceOnUse" x={0} y={0} width={W} height={H}>
          <path d={d} fill="none" stroke="#fff" strokeWidth={day + 8} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
        </mask>
      </defs>
      <path d={d} fill="none" stroke={mau} strokeWidth={day} strokeLinecap="round" mask={`url(#${id})`}
        strokeDasharray={dut ? '9 11' : undefined} strokeDashoffset={dut ? -(f - bd) * 0.6 : undefined} opacity={dut ? 0.9 : 1} />
      {e.cham !== false && p >= 1 && <circle cx={dx} cy={dy} r={day + 3} fill={mau} opacity={Math.sin(chay * Math.PI)} />}
    </g>
  );
};

const NutVe: React.FC<{n: Nut; toi: boolean}> = ({n, toi}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f - Math.round((n.tu ?? 0) * fps), fps, config: {damping: 14, stiffness: 130, mass: 0.8}});
  if (f < Math.round((n.tu ?? 0) * fps)) return null;
  const op = Math.min(1, p * 2) * (n.mo ?? 1);
  const wrap: React.CSSProperties = {position: 'absolute', left: n.x, top: n.y, width: n.w, height: n.h, opacity: op, transform: `scale(${0.8 + 0.2 * p})`, display: 'flex', alignItems: 'center', justifyContent: 'center'};
  const inkT = toi ? '#F2F0EA' : MAU.muc;
  if (n.loai === 'hop') {
    return (
      <div style={{...wrap, flexDirection: 'column', border: `2px solid ${n.sang ? MAU.do : toi ? '#EDEBE3' : MAU.muc}`, background: n.nen ?? 'transparent', boxSizing: 'border-box', gap: 6}}>
        <div style={{fontFamily: PHONG.serif, fontStyle: 'normal', fontWeight: 500, fontSize: Math.min(n.h * 0.36, 46, (n.w - 24) / (Math.max(1, (n.nhan ?? '').length) * 0.62)), lineHeight: 1.3, color: n.nen ? MAU.muc : inkT}}>{n.nhan}</div>
        {n.phu && <div style={{fontFamily: PHONG.mono, fontSize: 18, letterSpacing: 2, color: MAU.do}}>{n.phu}</div>}
      </div>
    );
  }
  if (n.loai === 'the-den') {
    return (
      <div style={{...wrap, justifyContent: 'flex-start', alignItems: 'flex-start', flexDirection: 'column', padding: '20px 28px', boxSizing: 'border-box', background: n.sang ? 'rgba(240,75,51,0.14)' : 'rgba(255,255,255,0.045)', border: `2px solid ${n.sang ? MAU.do : 'rgba(255,255,255,0.14)'}`, borderRadius: 6, gap: 8}}>
        <div style={{fontFamily: PHONG.mono, fontSize: 21, letterSpacing: 2, lineHeight: 1.4, color: MAU.do}}>{n.ma}</div>
        <div style={{fontFamily: PHONG.sans, fontWeight: 700, fontSize: Math.min(34, (n.w - 56) / (Math.max(1, (n.tieu ?? '').length) * 0.6)), color: '#fff', lineHeight: 1.25}}>{n.tieu}</div>
        <div style={{fontFamily: PHONG.sans, fontWeight: 400, fontSize: 27, color: '#B9B7B0', lineHeight: 1.28}}>{n.mo_ta}</div>
      </div>
    );
  }
  if (n.loai === 'chu') {
    return <div style={{...wrap, fontFamily: PHONG.sans, fontWeight: 600, fontSize: 30, color: n.sang ? MAU.cam : inkT}}>{n.nhan}</div>;
  }
  const phai = n.nhan_ben === 'phai';
  return (
    <div style={{...wrap, flexDirection: phai ? 'row' : 'column', gap: 14, justifyContent: phai ? 'flex-start' : 'center'}}>
      <BieuTuong ten={n.bieu_tuong ?? 'Circle'} co={phai ? n.h : Math.min(n.w, n.h - (n.co_nhan ?? 30) * 1.5)} nen={n.nen ?? 'trang'} vao={false} />
      {n.nhan && <div style={{fontFamily: PHONG.sans, fontWeight: 700, fontSize: n.co_nhan ?? (phai ? 38 : 30), color: inkT, whiteSpace: 'nowrap', textShadow: toi && n.bong ? '0 2px 8px rgba(0,0,0,0.75), 0 1px 2px rgba(0,0,0,0.9)' : undefined}}>{n.nhan}</div>}
      {n.khung_chon && (
        <>
          {[[-14, -14], [n.w + 4, -14], [-14, n.h + 4], [n.w + 4, n.h + 4]].map(([cx, cy], i) => (
            <div key={i} style={{position: 'absolute', left: cx, top: cy, width: 12, height: 12, background: '#fff', border: `2px solid ${MAU.xanh}`}} />
          ))}
          <div style={{position: 'absolute', inset: -10, border: `2px solid ${MAU.xanh}`, borderRadius: 4, pointerEvents: 'none'}} />
        </>
      )}
    </div>
  );
};

// Sơ đồ nối nút → nút: đường cong vẽ dần, chấm sáng chạy dọc đường, nút bật vào bằng lò xo.
export const SoDo: React.FC<SoDoProps> = ({nut, noi, toi = false}) => {
  const theo = new Map(nut.map((n) => [n.id, n]));
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H}}>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        {noi.map((e, i) => {
          const a = theo.get(e.tu), b = theo.get(e.den);
          return a && b ? <Canh key={i} e={e} a={a} b={b} i={i} /> : null;
        })}
      </svg>
      {nut.map((n) => <NutVe key={n.id} n={n} toi={toi} />)}
    </div>
  );
};
