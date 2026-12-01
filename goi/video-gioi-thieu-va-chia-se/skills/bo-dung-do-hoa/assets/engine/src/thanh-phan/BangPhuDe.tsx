import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {MAU, PHONG, ease, tien} from '../kieu';

export type BangPhuDeProps = {
  x?: number; y: number; w?: number;
  nhan?: string;                 // dòng mono nhỏ phía trên (ví dụ "BẰNG CHỨNG · 1,1 TRIỆU LƯỢT XEM")
  chu: Array<{t: string; k?: string} | string>;  // k="cam" để nhấn
  kieu?: 'toi' | 'sang';
  co?: number;
};

// Dải chú thích: một thanh bo góc trượt lên, từ khóa cam. Không phải phụ đề toàn câu.
export const BangPhuDe: React.FC<BangPhuDeProps> = ({x = 60, y, w = 960, nhan, chu, kieu = 'toi', co = 46}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f, fps, config: {damping: 16, stiffness: 120, mass: 0.8}});
  const toi = kieu === 'toi';
  const quet = tien(f, 3, 16, ease.ra);
  return (
    <div style={{position: 'absolute', left: x, top: y + (1 - p) * 60, width: w, opacity: Math.min(1, p * 2), display: 'flex', alignItems: 'stretch'}}>
      <div style={{width: 8, borderRadius: 4, background: MAU.cam, transformOrigin: 'top', transform: `scaleY(${quet})`}} />
      <div style={{marginLeft: 22, padding: '24px 30px 20px', borderRadius: 22, flex: 1, background: toi ? 'rgba(18,18,20,0.92)' : '#FFFFFF', boxShadow: '0 22px 54px rgba(30,20,10,0.22)', border: toi ? '1px solid rgba(255,255,255,0.08)' : '1px solid rgba(0,0,0,0.06)'}}>
        {nhan && <div style={{fontFamily: PHONG.mono, fontSize: 21, letterSpacing: 2, lineHeight: 1.4, color: toi ? '#A9A79F' : MAU.xam, marginBottom: 6}}>{nhan}</div>}
        <div style={{fontFamily: PHONG.sans, fontWeight: 700, fontSize: co, lineHeight: 1.25, color: toi ? '#fff' : MAU.muc, letterSpacing: '-0.015em'}}>
          {chu.map((c, i) => {
            const o = typeof c === 'string' ? {t: c} : c;
            return <span key={i} style={{color: o.k === 'cam' ? (toi ? '#F28A5C' : MAU.cam) : undefined}}>{o.t}{' '}</span>;
          })}
        </div>
      </div>
    </div>
  );
};
