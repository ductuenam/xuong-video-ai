import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {MAU, PHONG, ease, tien} from '../kieu';

export type TuChu = {t: string; k?: string; tu?: number; h?: string};
export type DongChu = {co?: number; tu?: Array<TuChu | string> | string; can?: 'giua' | 'trai'; cach?: number};
export type TieuDeProps = {
  x?: number; y?: number; w?: number; h?: number;
  dong: DongChu[];
  nhip?: number;      // giây giữa hai từ liên tiếp
  tu_dau?: number;    // trễ trước từ đầu tiên (giây)
  toi?: boolean;      // chữ trên nền tối
  hieu_ung?: string;  // mo-troi | mat-na | phong
  bong?: boolean;     // đổ bóng chữ khi đặt trực tiếp lên video/ảnh
};

// Kiểu từ: (cỡ so với cỡ dòng, họ chữ, độ đậm, màu sáng, màu tối)
const KIEU: Record<string, {s: number; f: 'sans' | 'serif'; w: number; it?: boolean; c: [string, string]; ls?: number; up?: boolean}> = {
  nhe: {s: 0.66, f: 'sans', w: 400, c: [MAU.xam, '#CFCDC5']},
  thuong: {s: 0.8, f: 'sans', w: 500, c: [MAU.muc, '#E9E7E0']},
  dam: {s: 1, f: 'sans', w: 700, c: [MAU.muc, '#FFFFFF'], ls: -0.02},
  serif: {s: 1.18, f: 'serif', w: 500, it: true, c: [MAU.muc, '#FFFFFF']},
  'cam-serif': {s: 1.18, f: 'serif', w: 500, it: true, c: [MAU.cam, '#F28A5C']},
  'xanh-serif': {s: 1.18, f: 'serif', w: 500, it: true, c: [MAU.xanh, '#6F95FF']},
  cam: {s: 1, f: 'sans', w: 700, c: [MAU.cam, '#F28A5C'], ls: -0.02},
  xanh: {s: 1.4, f: 'sans', w: 800, c: [MAU.xanh, '#6F95FF'], ls: -0.035},
  // 'vang': chữ nhấn cam vàng sáng (#FFD870) cho chữ đặt trực tiếp lên video/ảnh; đo màu với màu: ≥ 3:1 với tường xám sáng nhất (~130,121,118)
  vang: {s: 1, f: 'sans', w: 800, c: ['#FFD870', '#FFD870'], ls: -0.02},
  'lon-vang': {s: 1.5, f: 'sans', w: 900, c: ['#FFD870', '#FFD870'], ls: -0.04},
  lon: {s: 1.5, f: 'sans', w: 900, c: [MAU.muc, '#FFFFFF'], ls: -0.04},
  'lon-cam': {s: 1.5, f: 'sans', w: 900, c: [MAU.cam, '#F28A5C'], ls: -0.04},
  nho: {s: 0.5, f: 'sans', w: 500, c: [MAU.xam, '#D6D3CA'], ls: 0.04},
  hop: {s: 0.9, f: 'serif', w: 500, c: [MAU.muc, MAU.muc]},
  'hop-do': {s: 0.9, f: 'serif', w: 500, c: [MAU.trang, MAU.trang]},
};

// Ước bề rộng một dòng (px) theo số ký tự × cỡ × hệ số rộng của từng kiểu chữ (hơi dư để không tràn).
const RONG: Record<string, number> = {nhe: 0.56, thuong: 0.57, dam: 0.6, serif: 0.5, 'cam-serif': 0.5, 'xanh-serif': 0.5, cam: 0.6, vang: 0.62, 'lon-vang': 0.72, xanh: 0.64, lon: 0.72, 'lon-cam': 0.72, nho: 0.62, hop: 0.74, 'hop-do': 0.74};
const MIN_THU = 0.6;
const uocRong = (ds: TuChu[], co: number) =>
  ds.reduce((s, t, i) => {
    const k = t.k ?? 'dam';
    const cs = co * (KIEU[k] ?? KIEU.dam).s;
    return s + t.t.length * cs * (RONG[k] ?? 0.6) + (k.startsWith('hop') ? cs * 0.5 : 0) + (i ? co * 0.26 : 0);
  }, 0);

// Bóng gọn và đậm (không loang) để chữ đặt trực tiếp lên video/ảnh vẫn đọc được mà không phải phủ tối nền.
const BONG = '0 2px 8px rgba(0,0,0,0.75), 0 1px 2px rgba(0,0,0,0.9)';

const Tu: React.FC<{w: TuChu; co: number; vao: number; toi: boolean; hieu: string; bong?: boolean}> = ({w, co, vao, toi, hieu, bong}) => {
  const f = useCurrentFrame();
  const ky = KIEU[w.k ?? 'dam'] ?? KIEU.dam;
  const cs = co * ky.s;
  const h = w.h ?? hieu;
  const dai = h === 'phong' ? 20 : 15;
  const p = tien(f, vao, dai, h === 'phong' ? ease.nay : ease.ra);
  const mau = ky.c[toi ? 1 : 0];
  const base: React.CSSProperties = {
    display: 'inline-block',
    fontFamily: ky.f === 'serif' ? PHONG.serif : PHONG.sans,
    fontWeight: ky.w,
    fontStyle: ky.it ? 'italic' : 'normal',
    fontSize: cs,
    letterSpacing: `${(ky.ls ?? 0) * 1}em`,
    color: mau,
    // 1,25 chừa chỗ cho dấu chồng cao nhất (Ể Ẩ Ỗ Ổ...) của chữ hoa; không đặt thấp hơn.
    lineHeight: 1.25,
    whiteSpace: 'pre',
    textShadow: bong ? BONG : undefined,
  };
  if (w.k === 'hop' || w.k === 'hop-do') {
    const nen = w.k === 'hop' ? '#EDEBE3' : MAU.do;
    const quet = tien(f, vao, 14, ease.qua);
    return (
      <span style={{...base, position: 'relative', padding: `${cs * 0.3}px ${cs * 0.22}px ${cs * 0.08}px`, textTransform: 'uppercase', border: `${Math.max(2, cs * 0.04)}px solid ${w.k === 'hop' ? '#EDEBE3' : MAU.do}`}}>
        <span style={{position: 'absolute', inset: 0, background: nen, transformOrigin: 'left', transform: `scaleX(${quet})`}} />
        <span style={{position: 'relative', opacity: tien(f, vao + 4, 10)}}>{w.t}</span>
      </span>
    );
  }
  if (h === 'mat-na') {
    return (
      <span style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'bottom', padding: `${cs * 0.5}px 0 ${cs * 0.2}px`, margin: `${-cs * 0.5}px 0 ${-cs * 0.2}px`}}>
        <span style={{...base, transform: `translateY(${(1 - p) * 110}%)`}}>{w.t}</span>
      </span>
    );
  }
  const sc = h === 'phong' ? 1.25 - 0.25 * p : 1;
  return (
    <span
      style={{
        ...base,
        opacity: Math.min(1, p * 1.6),
        transform: `translateY(${(1 - p) * cs * 0.45}px) scale(${sc})`,
        filter: `blur(${(1 - p) * 9}px)`,
      }}
    >
      {w.t}
    </span>
  );
};

// Tiêu đề động: từng từ hiện lần lượt, trộn chữ không chân đậm với serif nghiêng, một từ nhấn cam/xanh.
export const TieuDe: React.FC<TieuDeProps> = ({x = 60, y = 0, w = 960, h, dong, nhip = 0.16, tu_dau = 0, toi = false, hieu_ung = 'mo-troi', bong = false}) => {
  const {fps} = useVideoConfig();
  let dem = 0;
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, height: h, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 0}}>
      {dong.map((d, i) => {
        let ds: TuChu[] = (typeof d.tu === 'string' ? d.tu.split(' ').map((t) => ({t})) : (d.tu ?? [])).map((t) => (typeof t === 'string' ? {t} : t));
        // Tự thu cỡ: chữ dài quá bề rộng thì thu nhỏ cả dòng (tối thiểu 60%); còn dài hơn nữa thì tách từng từ rồi cho xuống dòng.
        const co0 = d.co ?? 84;
        const tm = uocRong(ds, co0);
        const tl = Math.min(1, (w - 8) / tm);
        const co = co0 * Math.max(tl, MIN_THU);
        const xuong = tl < MIN_THU;
        if (xuong) ds = ds.flatMap((t) => (t.k?.startsWith('hop') ? [t] : t.t.split(' ').filter(Boolean).map((s, n) => ({...t, t: s, tu: n ? undefined : t.tu}))));
        return (
          <div key={i} style={{display: 'flex', flexWrap: xuong ? 'wrap' : 'nowrap', alignItems: 'baseline', justifyContent: d.can === 'trai' ? 'flex-start' : 'center', gap: co * 0.26, rowGap: co * 0.05, marginTop: i ? (d.cach ?? 0) : 0}}>
            {ds.map((t, j) => {
              const vao = Math.round((t.tu ?? tu_dau + dem++ * nhip) * fps);
              return <Tu key={j} w={t} co={co} vao={vao} toi={toi} hieu={hieu_ung} bong={bong} />;
            })}
          </div>
        );
      })}
    </div>
  );
};
