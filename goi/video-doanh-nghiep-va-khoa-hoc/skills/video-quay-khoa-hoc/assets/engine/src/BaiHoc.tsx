import React from 'react';
import {AbsoluteFill, Audio, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont as loadBeVietnam} from '@remotion/google-fonts/BeVietnamPro';
import {CAM, CAM2, MoBai, TongKet} from './NhanDien';

const THAN = loadBeVietnam('normal', {weights: ['600', '700'], subsets: ['vietnamese', 'latin']}).fontFamily;
const kep = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export type Buoc = {id: string; t0: number; t1: number; giong: string; dai: number; phuDe: string};
export type Hop = {t0: number; t1: number; x: number; y: number; w: number; h: number; ghi?: string; he_so?: number};
export type BaiProps = {
  khoa: string; so: string; ten: string;
  lech: number;              // giây trong tho.mp4 = giây sự kiện + lech
  batDau: number; ketThuc: number; // khoảng giờ sự kiện của phần màn hình
  buoc: Buoc[]; duong: [number, number, number][]; bam: {t: number; x: number; y: number}[];
  khoanh: Hop[]; phong: Hop[]; che?: Hop[];
  tua?: {t0: number; t1: number; he_so: number}[]; // đoạn chờ (Claude đang trả lời) tua nhanh
  anChuot?: {t0: number; t1: number}[]; // đoạn ghép từ video quay ngoài (đã có chuột thật): không vẽ chuột ảo
  tongKet: {y: string[]; baiTap: string};
  nhac?: string; tiengBam?: string;
  khongThuongHieu?: boolean; // true: bỏ tên thương hiệu, intro, outro, dấu bản quyền
  thuongHieu?: string;       // tên thương hiệu của khách (cấu hình "thuongHieu")
};

export const F_MOBAI = 105, F_TONGKET = 210;

// Đổi giờ sự kiện ↔ giờ trên phần màn hình (sau khi tua nhanh các đoạn chờ)
const tuaCua = (p: BaiProps) => (p.tua ?? []).filter((z) => z.t1 > z.t0).sort((a, b) => a.t0 - b.t0);
export const raTuSuKien = (p: BaiProps, t: number) => {
  let o = t - p.batDau;
  for (const z of tuaCua(p)) {
    const chong = Math.max(0, Math.min(t, z.t1) - Math.max(p.batDau, z.t0));
    o -= chong * (1 - 1 / z.he_so);
  }
  return o;
};
const suKienTuRa = (p: BaiProps, o: number) => {
  let t = p.batDau, con = o;
  for (const z of tuaCua(p)) {
    const thuong = Math.max(0, z.t0 - t);
    if (con <= thuong) return t + con;
    con -= thuong; t = Math.max(t, z.t0);
    const dai = (z.t1 - t) / z.he_so;
    if (con <= dai) return t + con * z.he_so;
    con -= dai; t = z.t1;
  }
  return t + con;
};
const doanVideo = (p: BaiProps) => {
  const ds: {t0: number; t1: number; k: number}[] = []; let t = p.batDau;
  for (const z of tuaCua(p)) {
    if (z.t0 > t) ds.push({t0: t, t1: z.t0, k: 1});
    ds.push({t0: Math.max(t, z.t0), t1: z.t1, k: z.he_so}); t = z.t1;
  }
  if (p.ketThuc > t) ds.push({t0: t, t1: p.ketThuc, k: 1});
  return ds;
};
export const soKhungMan = (p: BaiProps, fps = 30) => Math.round(raTuSuKien(p, p.ketThuc) * fps);
export const soKhungThan = (p: BaiProps, fps = 30) => F_MOBAI + soKhungMan(p, fps) + F_TONGKET;

// Vị trí chuột tại giờ sự kiện t (nội suy giữa các điểm đã ghi)
const viTriChuot = (duong: [number, number, number][], t: number): [number, number] => {
  if (!duong.length || t <= duong[0][0]) return duong.length ? [duong[0][1], duong[0][2]] : [960, 600];
  let lo = 0, hi = duong.length - 1;
  if (t >= duong[hi][0]) return [duong[hi][1], duong[hi][2]];
  while (hi - lo > 1) {
    const m = (lo + hi) >> 1;
    if (duong[m][0] <= t) lo = m; else hi = m;
  }
  const a = duong[lo], b = duong[hi], u = (t - a[0]) / Math.max(1e-6, b[0] - a[0]);
  return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
};

const muc = (t: number, t0: number, t1: number, vao = 0.45) =>
  Math.min(interpolate(t, [t0, t0 + vao], [0, 1], kep), interpolate(t, [t1 - vao, t1], [1, 0], kep));
const em = (u: number) => u * u * (3 - 2 * u);

const ConTro: React.FC<{x: number; y: number}> = ({x, y}) => (
  <div style={{position: 'absolute', left: x, top: y, width: 0, height: 0}}>
    <div style={{position: 'absolute', left: -26, top: -26, width: 52, height: 52, borderRadius: 99, background: 'radial-gradient(circle, rgba(255,138,61,0.45) 0%, rgba(255,138,61,0) 70%)'}} />
    <svg width="34" height="40" viewBox="0 0 34 40" style={{position: 'absolute', left: -3, top: -2, filter: 'drop-shadow(0 3px 5px rgba(0,0,0,0.35))'}}>
      <path d="M3 2 L3 32 L11 25 L16.5 37 L22 34.5 L16.6 23 L27.5 23 Z" fill="#FFFFFF" stroke="#1D1B1A" strokeWidth="2.4" strokeLinejoin="round" />
    </svg>
  </div>
);

const GonBam: React.FC<{x: number; y: number; u: number}> = ({x, y, u}) => (
  <div style={{position: 'absolute', left: x - 70 * u, top: y - 70 * u, width: 140 * u, height: 140 * u, borderRadius: 999,
    border: `${6 * (1 - u) + 1}px solid ${CAM2}`, opacity: 1 - u}} />
);

const Khoanh: React.FC<{h: Hop; u: number}> = ({h, u}) => {
  const tren = h.y > 90;
  return (
    <div style={{position: 'absolute', left: h.x, top: h.y, width: h.w, height: h.h, opacity: u, transform: `scale(${interpolate(u, [0, 1], [1.06, 1])})`}}>
      <div style={{position: 'absolute', inset: 0, borderRadius: 18, border: `5px solid ${CAM}`, boxShadow: `0 0 0 9999px rgba(14,10,8,${0.28 * u}), 0 0 26px rgba(232,84,15,0.55)`}} />
      {h.ghi ? (
        <div style={{position: 'absolute', [h.x + h.w / 2 > 1300 ? 'right' : 'left']: -5, [tren ? 'bottom' : 'top']: h.h + 10, whiteSpace: 'nowrap', padding: '10px 20px', borderRadius: 12,
          background: CAM, color: '#fff', fontFamily: THAN, fontWeight: 700, fontSize: 30, boxShadow: '0 8px 20px rgba(0,0,0,0.3)'} as React.CSSProperties}>{h.ghi}</div>
      ) : null}
    </div>
  );
};

const ManHinh: React.FC<{p: BaiProps}> = ({p}) => {
  const fr = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = suKienTuRa(p, fr / fps);
  const dangTua = tuaCua(p).find((z) => t >= z.t0 && t < z.t1);
  // phóng to: đưa tâm vùng về giữa khung, giữ khung không lộ viền
  let s = 1, tx = 0, ty = 0;
  for (const z of p.phong) {
    const k = em(muc(t, z.t0, z.t1, 0.7));
    if (k <= 0) continue;
    const toiDa = Math.min(1920 / (z.w + 120), 1000 / (z.h + 160));
    s = 1 + (Math.max(1, Math.min(z.he_so ?? 1.5, toiDa)) - 1) * k;
    const cx = z.x + z.w / 2, cy = z.y + z.h / 2;
    const mx = cx + (960 - cx) * k, my = cy + (540 - cy) * k;
    tx = Math.min(0, Math.max(1920 - 1920 * s, mx - cx * s));
    ty = Math.min(0, Math.max(1080 - 1080 * s, my - cy * s));
  }
  const [cx, cy] = viTriChuot(p.duong, t);
  const o = fr / fps;
  const phuDe = p.buoc.find((b) => { const r0 = raTuSuKien(p, b.t0); return o >= r0 && o <= r0 + b.dai + 0.15; });
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{transformOrigin: '0 0', transform: `translate(${tx}px, ${ty}px) scale(${s})`}}>
        {doanVideo(p).map((d, i) => {
          const tu = Math.round(raTuSuKien(p, d.t0) * fps), den = Math.round(raTuSuKien(p, d.t1) * fps);
          return den > tu ? (
            <Sequence key={'v' + i} from={tu} durationInFrames={den - tu}>
              <OffthreadVideo src={staticFile('tho.mp4')} startFrom={Math.round((d.t0 + p.lech) * fps)} playbackRate={d.k} muted />
            </Sequence>
          ) : null;
        })}
        {(p.che ?? []).filter((h) => t >= h.t0 && t <= h.t1).map((h, i) => (
          <div key={'m' + i} style={{position: 'absolute', left: h.x, top: h.y, width: h.w, height: h.h, borderRadius: 8,
            backdropFilter: 'blur(14px)', WebkitBackdropFilter: 'blur(14px)', background: 'rgba(200,200,200,0.35)'} as React.CSSProperties} />
        ))}
        {p.khoanh.map((h, i) => {
          const u = muc(t, h.t0, h.t1, 0.35);
          return u > 0 ? <Khoanh key={i} h={h} u={u} /> : null;
        })}
        {p.bam.map((b, i) => {
          const u = (t - b.t) / 0.55;
          return u >= 0 && u <= 1 ? <GonBam key={i} x={b.x} y={b.y} u={u} /> : null;
        })}
        {(p.anChuot ?? []).some((z) => t >= z.t0 && t <= z.t1) ? null : <ConTro x={cx} y={cy} />}
      </AbsoluteFill>
      {dangTua ? (
        <div style={{position: 'absolute', right: 40, top: 36, padding: '10px 20px', borderRadius: 999, background: 'rgba(14,10,8,0.84)',
          color: '#fff', fontFamily: THAN, fontWeight: 700, fontSize: 28}}>⏩ Tua nhanh ×{dangTua.he_so}</div>
      ) : null}
      {phuDe && phuDe.phuDe ? (
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 46, display: 'flex', justifyContent: 'center',
          opacity: muc(o, raTuSuKien(p, phuDe.t0), raTuSuKien(p, phuDe.t0) + phuDe.dai + 0.15, 0.15)}}>
          <div style={{maxWidth: 1500, padding: '12px 28px', borderRadius: 14, background: 'rgba(14,10,8,0.84)', color: '#FFFFFF',
            fontFamily: THAN, fontWeight: 600, fontSize: 36, lineHeight: 1.35, textAlign: 'center'}}>{phuDe.phuDe}</div>
        </div>
      ) : null}
      {p.buoc.map((b) => (
        <Sequence key={b.id} from={Math.round(raTuSuKien(p, b.t0) * fps)} durationInFrames={Math.ceil((b.dai + 0.3) * fps)}>
          <Audio src={staticFile(b.giong)} />
        </Sequence>
      ))}
      {p.tiengBam ? p.bam.map((b, i) => (
        <Sequence key={'c' + i} from={Math.max(0, Math.round(raTuSuKien(p, b.t) * fps))} durationInFrames={20}>
          <Audio src={staticFile(p.tiengBam!)} volume={0.35} />
        </Sequence>
      )) : null}
    </AbsoluteFill>
  );
};

// Thân bài (chưa intro, outro): màn mở bài → màn hình → tổng kết. Dấu bản quyền đóng sau bằng dong_dau.py.
export const ThanBai: React.FC<BaiProps> = (p) => {
  const {fps, durationInFrames} = useVideoConfig();
  const fMan = soKhungMan(p, fps);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Sequence durationInFrames={F_MOBAI}><MoBai khoa={p.khoa} so={p.so} ten={p.ten} anDauHieu={p.khongThuongHieu} thuongHieu={p.thuongHieu} /></Sequence>
      <Sequence from={F_MOBAI} durationInFrames={fMan}><ManHinh p={p} /></Sequence>
      <Sequence from={F_MOBAI + fMan} durationInFrames={F_TONGKET}><TongKet y={p.tongKet.y} baiTap={p.tongKet.baiTap} /></Sequence>
      {p.nhac ? (
        <Audio src={staticFile(p.nhac)} loop volume={(f) => 0.07 * Math.min(interpolate(f, [0, 30], [0, 1], kep), interpolate(f, [durationInFrames - 45, durationInFrames], [1, 0], kep))} />
      ) : null}
    </AbsoluteFill>
  );
};
