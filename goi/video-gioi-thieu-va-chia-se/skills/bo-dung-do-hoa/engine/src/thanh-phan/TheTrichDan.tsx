import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {MAU, PHONG, tien} from '../kieu';
import {BieuTuong} from './BieuTuong';

export type TheTrichDanProps = {
  x: number; y: number; w: number;
  ten: string; phu?: string;      // dòng tên + dòng phụ (không dùng tên/logo thật nếu không cần)
  van_ban: string;                // nội dung gõ dần (có thể nhiều đoạn, ngăn bằng \n)
  go_tu?: number; toc_do?: number; // giây bắt đầu gõ, số ký tự mỗi giây
  moc?: Array<[number, number]>;   // thay cho go_tu/toc_do: các mốc [giây, số ký tự đã gõ] nối thẳng, để gõ khớp từng câu lời
  chon?: [number, number];        // bôi xanh đoạn ký tự [từ, đến) sau khi gõ xong
  chan?: string[];                // dòng nhỏ dưới (lượt xem, ngày...)
  co?: number;
};

// Thẻ trích dẫn kiểu bài đăng mạng xã hội, dựng bằng vector (không chụp màn hình), chữ gõ dần.
export const TheTrichDan: React.FC<TheTrichDanProps> = ({x, y, w, ten, phu, van_ban, go_tu = 0.5, toc_do = 36, moc, chon, chan, co = 38}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f, fps, config: {damping: 16, stiffness: 110, mass: 0.9}});
  const t = f / fps;
  const n = moc && moc.length > 1
    ? Math.max(0, Math.floor(interpolate(t, moc.map((m) => m[0]), moc.map((m) => m[1]), {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})))
    : Math.max(0, Math.floor((t - go_tu) * toc_do));
  const hien = van_ban.slice(0, n);
  const tXong = moc && moc.length > 1 ? moc[moc.length - 1][0] : go_tu + van_ban.length / toc_do;
  const bo = chon && n >= van_ban.length ? tien(f, Math.round((tXong + 0.3) * fps), 12) : 0;
  const phan = (s: string, off: number) => {
    if (!chon || bo === 0) return s;
    const a = Math.max(0, chon[0] - off), b = Math.min(s.length, chon[1] - off);
    if (b <= a) return s;
    return (<>{s.slice(0, a)}<span style={{background: `rgba(47,107,240,${0.55 * bo})`, borderRadius: 4}}>{s.slice(a, b)}</span>{s.slice(b)}</>);
  };
  let off = 0;
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, opacity: Math.min(1, p * 2), transform: `translateY(${(1 - p) * 80}px) scale(${0.94 + 0.06 * p})`, background: '#000', border: '1px solid #2F3336', borderRadius: 34, padding: '34px 38px', boxSizing: 'border-box', boxShadow: '0 40px 100px rgba(0,0,0,0.45)'}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 18, marginBottom: 24}}>
        <div style={{width: 72, height: 72, borderRadius: 36, background: '#2A2D31', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><BieuTuong ten="UserRound" co={42} nen="khong" mau="#9AA0A6" vao={false} /></div>
        <div>
          <div style={{fontFamily: PHONG.sans, fontWeight: 700, fontSize: 32, color: '#E7E9EA'}}>{ten}</div>
          {phu && <div style={{fontFamily: PHONG.sans, fontSize: 26, color: '#71767B'}}>{phu}</div>}
        </div>
      </div>
      <div style={{fontFamily: PHONG.sans, fontWeight: 400, fontSize: co, lineHeight: 1.36, color: '#E7E9EA', minHeight: co * 1.36 * 5}}>
        {hien.split('\n').map((d, i, a) => {
          const o = off; off += d.length + 1;
          return <div key={i} style={{marginBottom: i < a.length - 1 ? co * 0.5 : 0}}>{phan(d, o)}{i === a.length - 1 && n < van_ban.length && <span style={{display: 'inline-block', width: 3, height: co, background: MAU.xanh, verticalAlign: 'middle', marginLeft: 3}} />}</div>;
        })}
      </div>
      {chan && <div style={{marginTop: 24, paddingTop: 20, borderTop: '1px solid #2F3336', fontFamily: PHONG.sans, fontSize: 28, color: '#71767B', display: 'flex', gap: 28}}>{chan.map((c, i) => <span key={i}>{c}</span>)}</div>}
    </div>
  );
};
