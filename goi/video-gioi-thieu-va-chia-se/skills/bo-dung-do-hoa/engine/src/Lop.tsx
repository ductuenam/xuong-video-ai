import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {BieuTuong} from './BieuTuong';
import {BONG, FPS, PHONG, W, coVua, ease, tien, type Mau} from './kieu';

// Mọi `luc` ở đây là giây tính từ đầu lớp. Vị trí do khuôn quyết định, người viết bảng không phải đặt tọa độ.
export type Chung = {mau: Mau; trenHinh: boolean};
const LE = 80;
const RONG = W - 2 * LE;
const loXo = (f: number, luc: number) => spring({frame: f - Math.round(luc * FPS), fps: FPS, config: {damping: 16, stiffness: 120, mass: 0.8}});
const mauChu = ({mau, trenHinh}: Chung) => (trenHinh ? '#FFFFFF' : mau.muc);
const mauNhan = ({mau, trenHinh}: Chung) => (trenHinh ? mau.nhan_tren_hinh : mau.nhan);

// Vị trí chữ: [mép trên, chiều cao]. "tren" và "duoi" chừa vùng giữa khung cho khuôn mặt.
const TRI: Record<string, [number, number]> = {tren: [170, 300], giua: [500, 700], duoi: [1060, 290]};

// Chữ nhấn: từng từ hiện lần lượt; phần đặt trong *dấu sao* là chữ nhấn màu.
export const Chu: React.FC<Chung & {dong: string[]; vi_tri?: string; co?: number}> = ({dong, vi_tri = 'giua', co = 100, ...c}) => {
  const f = useCurrentFrame();
  const [top, height] = TRI[vi_tri];
  const coDong = Math.min(...dong.map((d) => coVua(d.replace(/\*/g, ''), co, RONG)), height / (dong.length * 1.3));
  let dem = 0;
  return (
    <div style={{position: 'absolute', left: LE, top, width: RONG, height, display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
      {dong.map((d, i) => (
        <div key={i} style={{display: 'flex', justifyContent: 'center', gap: coDong * 0.26, whiteSpace: 'nowrap'}}>
          {d.split('*').flatMap((doan, k) => doan.split(' ').filter(Boolean).map((t) => ({t, nhan: k % 2 === 1}))).map((x, j) => {
            const p = tien(f, dem++ * 3, 14);
            return (
              <span key={j} style={{display: 'inline-block', fontFamily: PHONG, fontWeight: 800, fontSize: coDong, lineHeight: 1.3, letterSpacing: '-0.02em', color: x.nhan ? mauNhan(c) : mauChu(c), textShadow: c.trenHinh ? BONG : undefined, opacity: p, transform: `translateY(${(1 - p) * coDong * 0.4}px)`}}>{x.t}</span>
            );
          })}
        </div>
      ))}
    </div>
  );
};

// Con số lớn đếm tăng dần, kèm một dòng giải thích.
export const So: React.FC<Chung & {so: number; hau_to?: string; chu?: string; vi_tri?: string}> = ({so, hau_to = '', chu = '', vi_tri = 'giua', ...c}) => {
  const f = useCurrentFrame();
  const [top, height] = TRI[vi_tri];
  const le = (String(so).split('.')[1] ?? '').length; // giữ đúng số chữ số lẻ đã khai
  const viet = (v: number) => v.toLocaleString('vi-VN', {minimumFractionDigits: le, maximumFractionDigits: le}) + hau_to;
  const bong = c.trenHinh ? BONG : undefined;
  return (
    <div style={{position: 'absolute', left: LE, top, width: RONG, height, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontFamily: PHONG, opacity: tien(f, 0, 10)}}>
      <div style={{whiteSpace: 'nowrap', fontWeight: 800, fontSize: Math.min(coVua(viet(so), 300, RONG), height * 0.5), lineHeight: 1.25, letterSpacing: '-0.03em', fontVariantNumeric: 'tabular-nums', color: mauNhan(c), textShadow: bong}}>{viet(so * tien(f, 0, 36))}</div>
      {chu && <div style={{fontWeight: 700, fontSize: coVua(chu, 56, RONG), lineHeight: 1.35, whiteSpace: 'nowrap', color: mauChu(c), textShadow: bong}}>{chu}</div>}
    </div>
  );
};

const TieuDe: React.FC<Chung & {chu: string}> = ({chu, ...c}) => {
  const f = useCurrentFrame();
  const p = tien(f, 0, 14);
  return (
    <div style={{position: 'absolute', left: LE, top: 190, width: RONG, textAlign: 'center', whiteSpace: 'nowrap', fontFamily: PHONG, fontWeight: 800, fontSize: coVua(chu, 76, RONG), lineHeight: 1.3, letterSpacing: '-0.02em', color: mauChu(c), textShadow: c.trenHinh ? BONG : undefined, opacity: p, transform: `translateY(${(1 - p) * 30}px)`}}>{chu}</div>
  );
};

const the = (mau: Mau): React.CSSProperties => ({position: 'absolute', boxSizing: 'border-box', background: mau.the, borderRadius: 30, boxShadow: '0 20px 50px rgba(20,15,10,0.16)', fontFamily: PHONG, color: mau.muc});

export type Muc = {ten: string; phu?: string; bieu_tuong?: string; luc: number};

// Sơ đồ các bước (2–5 bước): từng thẻ hiện đúng lúc nói, nét nối vẽ dần xuống thẻ sau.
export const CacBuoc: React.FC<Chung & {tieu_de?: string; muc: Muc[]}> = ({tieu_de, muc, ...c}) => {
  const f = useCurrentFrame();
  const {mau} = c;
  const khe = 44;
  const cao = Math.min(200, (960 - khe * (muc.length - 1)) / muc.length);
  const dau = 360 + (960 - cao * muc.length - khe * (muc.length - 1)) / 2;
  const rongChu = RONG - 220;
  return (
    <>
      {tieu_de && <TieuDe {...c} chu={tieu_de} />}
      {muc.map((m, i) => {
        const p = loXo(f, m.luc);
        const noi = tien(f, Math.round(m.luc * FPS) - 8, 12, ease.qua);
        const y = dau + i * (cao + khe);
        return (
          <React.Fragment key={i}>
            {i > 0 && <div style={{position: 'absolute', left: LE + 88, top: y - khe, width: 6, height: khe * noi, background: mau.nhan}} />}
            <div style={{...the(mau), left: LE, top: y, width: RONG, height: cao, display: 'flex', alignItems: 'center', gap: 32, padding: '0 36px', opacity: Math.min(1, p * 2), transform: `translateY(${(1 - p) * 40}px)`}}>
              <div style={{width: 110, height: 110, flexShrink: 0, borderRadius: 32, background: mau.nhan, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                {m.bieu_tuong ? <BieuTuong ten={m.bieu_tuong} co={60} mau="#FFFFFF" /> : <span style={{fontWeight: 800, fontSize: 60, color: '#FFFFFF'}}>{i + 1}</span>}
              </div>
              <div style={{whiteSpace: 'nowrap', lineHeight: 1.3}}>
                <div style={{fontWeight: 800, fontSize: coVua(m.ten, 54, rongChu)}}>{m.ten}</div>
                {m.phu && <div style={{fontWeight: 500, fontSize: coVua(m.phu, 38, rongChu), color: mau.phu}}>{m.phu}</div>}
              </div>
            </div>
          </React.Fragment>
        );
      })}
    </>
  );
};

export type Ben = {ten: string; y: string[]; luc: number};

// So sánh hai bên: hai thẻ xếp trên dưới để chữ đủ lớn trên điện thoại; thẻ dưới (cách nên làm) có viền nhấn.
export const SoSanh: React.FC<Chung & {tieu_de?: string; ben: Ben[]}> = ({tieu_de, ben, ...c}) => {
  const f = useCurrentFrame();
  const {mau} = c;
  return (
    <>
      {tieu_de && <TieuDe {...c} chu={tieu_de} />}
      {ben.map((b, i) => {
        const p = loXo(f, b.luc);
        const tot = i === 1;
        return (
          <div key={i} style={{...the(mau), left: LE, top: 360 + i * 490, width: RONG, height: 460, padding: '0 48px', display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 14, border: `5px solid ${tot ? mau.nhan : 'transparent'}`, opacity: Math.min(1, p * 2), transform: `translateX(${(1 - p) * (tot ? 60 : -60)}px)`}}>
            <div style={{whiteSpace: 'nowrap', fontWeight: 800, fontSize: coVua(b.ten, 58, RONG - 110), lineHeight: 1.3}}>{b.ten}</div>
            {b.y.map((t, k) => (
              <div key={k} style={{display: 'flex', alignItems: 'center', gap: 20, whiteSpace: 'nowrap', fontWeight: 500, fontSize: coVua(t, 44, RONG - 180), lineHeight: 1.35}}>
                <BieuTuong ten={tot ? 'tich' : 'dau-cham'} co={44} mau={tot ? mau.nhan : mau.phu} net={3} />{t}
              </div>
            ))}
          </div>
        );
      })}
    </>
  );
};

export type DongPhuDe = {text: string; start: number; end: number};

// Phụ đề một dòng, cùng một vị trí và một cỡ chữ cho cả video (cỡ theo dòng dài nhất; 0,52 = bề rộng trung bình một ký tự).
export const PhuDe: React.FC<{dong: DongPhuDe[]; y: number; canh: {tu: number; den: number; trenHinh: boolean; phu_de: boolean}[]; mau: Mau}> = ({dong, y, canh, mau}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const co = Math.min(54, 900 / (Math.max(1, ...dong.map((x) => x.text.length)) * 0.52));
  const d = dong.find((x) => t >= x.start && t < x.end);
  const c = canh.find((x) => t >= x.tu && t < x.den) ?? canh[canh.length - 1];
  if (!d || !c?.phu_de) return null;
  return (
    <div style={{position: 'absolute', left: 90, top: y, width: 900, textAlign: 'center', whiteSpace: 'nowrap', fontFamily: PHONG, fontWeight: 700, fontSize: co, lineHeight: 1.3, color: c.trenHinh ? '#FFFFFF' : mau.muc, textShadow: c.trenHinh ? BONG : undefined, opacity: tien(f, Math.round(d.start * fps), 4)}}>{d.text}</div>
  );
};
