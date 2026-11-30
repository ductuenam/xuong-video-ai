import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, staticFile, useCurrentFrame} from 'remotion';
import {FPS, PHONG, type Mau} from './kieu';

export type NenProps = {nen: 'nguoi' | 'mau' | 'anh' | 'canh'; tep?: string; tu_giay?: number; fx?: number; fy?: number; nhan_ai?: string[]};

// Nền cảnh. Video và ảnh giữ nguyên như gốc: không làm mờ, không phủ hạt, không hạ sáng, không tự phóng.
export const Nen: React.FC<NenProps & {mau: Mau}> = ({nen, tep, tu_giay = 0, fx = 0.5, fy = 0.5, nhan_ai, mau}) => {
  const f = useCurrentFrame();
  const phu: React.CSSProperties = {width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${fx * 100}% ${fy * 100}%`};
  if (nen === 'anh') return <AbsoluteFill><Img src={staticFile(tep!)} style={phu} /></AbsoluteFill>;
  if (nen === 'nguoi' || nen === 'canh') {
    return (
      <AbsoluteFill>
        <OffthreadVideo src={staticFile(tep!)} muted trimBefore={Math.round(tu_giay * FPS)} style={phu} />
        {nhan_ai && (
          <div style={{position: 'absolute', right: 24, top: 1668, width: 300, height: 112, boxSizing: 'border-box', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', background: 'rgb(18,12,8)', borderRadius: 22, color: '#fff', fontFamily: PHONG, fontWeight: 700, fontSize: 26, lineHeight: 1.3}}>
            {nhan_ai.map((t, i) => <div key={i}>{t}</div>)}
          </div>
        )}
      </AbsoluteFill>
    );
  }
  const troi = (f * 0.15) % 16; // chấm trôi rất chậm để nền có hơi thở
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 42%, ${mau.nen} 0%, ${mau.nen_2} 100%)`}}>
      <AbsoluteFill style={{opacity: 0.08, backgroundImage: `radial-gradient(circle, ${mau.muc} 1.3px, transparent 1.9px)`, backgroundSize: '16px 16px', backgroundPosition: `${troi}px ${troi}px`}} />
    </AbsoluteFill>
  );
};
