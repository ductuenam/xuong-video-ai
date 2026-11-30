import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {MAU, PHONG} from '../kieu';

const cham = (mau: string, buoc = 16) =>
  `radial-gradient(circle, ${mau} 1.3px, transparent 1.9px) 0 0 / ${buoc}px ${buoc}px`;

const Chu: React.FC<{vt: React.CSSProperties; t: string; mau: string}> = ({vt, t, mau}) => (
  <div style={{position: 'absolute', fontFamily: PHONG.mono, fontSize: 20, letterSpacing: 2, color: mau, ...vt}}>{t}</div>
);

// Nền cảnh: kem (chấm nhỏ + góc dấu cộng), den, do, xanh, hoang-hon (bầu trời hoàng hôn), trang.
export const Nen: React.FC<{loai: string; nhan?: string[]}> = ({loai, nhan}) => {
  const f = useCurrentFrame();
  const troi = (f * 0.15) % 16; // chấm trôi rất chậm để nền có hơi thở
  if (loai === 'den') {
    return (
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 38%, #1B1B1F 0%, ${MAU.den} 70%)`}}>
        <AbsoluteFill style={{background: cham('rgba(255,255,255,0.055)'), backgroundPosition: `${troi}px ${troi}px`}} />
      </AbsoluteFill>
    );
  }
  if (loai === 'do') {
    return (
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 40%, #F5573D 0%, ${MAU.do} 55%, #D93C26 100%)`}}>
        <Chu vt={{left: 60, top: 70}} t={nhan?.[0] ?? ''} mau="rgba(20,20,20,0.7)" />
        <Chu vt={{right: 60, top: 70}} t={nhan?.[1] ?? ''} mau="rgba(20,20,20,0.7)" />
        <Chu vt={{left: 60, bottom: 70}} t={nhan?.[2] ?? ''} mau="rgba(20,20,20,0.7)" />
      </AbsoluteFill>
    );
  }
  if (loai === 'xanh') {
    return <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, #3A6CF0 0%, #2456E8 50%, #17389E 100%)'}} />;
  }
  if (loai === 'hoang-hon') {
    return (
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(180deg, #0B1B3D 0%, #1C3A6E 28%, #5F6F9A 46%, #E58A4A 58%, #F2B26B 62%, #3A1E22 72%, #120B0E 100%)',
        }}
      />
    );
  }
  if (loai === 'trang') return <AbsoluteFill style={{background: MAU.trang}} />;
  // kem (mặc định)
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 42%, #F8F6F0 0%, ${MAU.kem} 62%, #ECE9DF 100%)`}}>
      <AbsoluteFill style={{background: cham('rgba(20,20,20,0.075)'), backgroundPosition: `${troi}px ${troi}px`}} />
      <Chu vt={{left: 46, top: 52}} t="+" mau="rgba(20,20,20,0.28)" />
      <Chu vt={{right: 46, top: 52}} t="+" mau="rgba(20,20,20,0.28)" />
      <Chu vt={{left: 46, bottom: 52}} t="+" mau="rgba(20,20,20,0.28)" />
      <Chu vt={{right: 46, bottom: 52}} t="+" mau="rgba(20,20,20,0.28)" />
    </AbsoluteFill>
  );
};
