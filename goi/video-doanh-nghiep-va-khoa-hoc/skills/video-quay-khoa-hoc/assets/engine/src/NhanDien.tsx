import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont as loadBeVietnam} from '@remotion/google-fonts/BeVietnamPro';

// Bộ nhận diện của KHÁCH: đổi 2 màu chính ở đây cho hợp thương hiệu (mã màu hex). Phông Be Vietnam Pro (giấy phép OFL).
export const CAM = '#E8540F';   // màu chính: khung khoanh, số bài, ô số tổng kết
export const CAM2 = '#FF8A3D';  // màu phụ: tên khóa, viền bài tập, gợn bấm
const NEN_TOI = '#0E0A08';
const TIEU_DE = loadBeVietnam('normal', {weights: ['800'], subsets: ['vietnamese', 'latin']}).fontFamily;
const THAN = loadBeVietnam('normal', {weights: ['500', '600', '700'], subsets: ['vietnamese', 'latin']}).fontFamily;
const kep = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const NenToi: React.FC = () => (
  <AbsoluteFill style={{background: `radial-gradient(circle at 75% 30%, ${CAM}33 0%, ${NEN_TOI} 55%)`}} />
);

// Màn tên bài (3,5 giây đầu phần thân): tên khóa (+ thương hiệu nếu có), số bài, tên bài.
export const MoBai: React.FC<{khoa: string; so: string; ten: string; anDauHieu?: boolean; thuongHieu?: string; mauChinh?: string; mauPhu?: string}> = ({khoa, so, ten, anDauHieu, thuongHieu, mauChinh, mauPhu}) => {
  const c1 = mauChinh || CAM; const c2 = mauPhu || CAM2;
  const fr = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const n = (giay: number) => spring({frame: fr - Math.round(giay * fps), fps, config: {damping: 15, stiffness: 150, mass: 0.7}});
  const tat = interpolate(fr, [durationInFrames - 10, durationInFrames], [1, 0], kep);
  const vao = (giay: number) => {
    const v = n(giay);
    return {opacity: Math.min(1, v * 1.6), transform: `translateY(${interpolate(v, [0, 1], [36, 0])}px)`} as React.CSSProperties;
  };
  const dong1 = !anDauHieu && thuongHieu ? `${thuongHieu} · ${khoa}` : khoa;
  return (
    <AbsoluteFill style={{background: NEN_TOI}}>
      <AbsoluteFill style={{opacity: tat}}>
        <NenToi />
        <div style={{position: 'absolute', left: 140, right: 140, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
          <div style={{...vao(0.1), fontFamily: THAN, fontWeight: 700, fontSize: 30, color: c2, letterSpacing: 2, textTransform: 'uppercase'}}>{dong1}</div>
          <div style={{...vao(0.25), marginTop: 30, fontFamily: TIEU_DE, fontWeight: 800, fontSize: 64, color: c1, letterSpacing: 1}}>BÀI {so}</div>
          <div style={{...vao(0.4), marginTop: 8, fontFamily: TIEU_DE, fontWeight: 800, fontSize: ten.length > 46 ? 70 : 88, lineHeight: 1.12, color: '#FFFFFF', maxWidth: 1500, textWrap: 'balance'} as React.CSSProperties}>{ten}</div>
          <div style={{...vao(0.6), marginTop: 40, width: interpolate(n(0.6), [0, 1], [0, 220]), height: 8, borderRadius: 8, background: c1}} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// Màn tổng kết cuối bài: tối đa 4 ý hiện lần lượt, kèm bài tập.
export const TongKet: React.FC<{y: string[]; baiTap: string}> = ({y, baiTap}) => {
  const fr = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const n = (giay: number) => spring({frame: fr - Math.round(giay * fps), fps, config: {damping: 15, stiffness: 150}});
  const tat = interpolate(fr, [durationInFrames - 10, durationInFrames], [1, 0], kep);
  const vao = (giay: number) => {
    const v = n(giay);
    return {opacity: Math.min(1, v * 1.6), transform: `translateX(${interpolate(v, [0, 1], [-40, 0])}px)`} as React.CSSProperties;
  };
  return (
    <AbsoluteFill style={{background: NEN_TOI}}>
      <AbsoluteFill style={{opacity: tat}}>
        <NenToi />
        <div style={{position: 'absolute', left: 160, right: 160, top: 130}}>
          <div style={{...vao(0), fontFamily: TIEU_DE, fontWeight: 800, fontSize: 70, color: '#FFFFFF'}}>Tóm tắt bài học</div>
          <div style={{marginTop: 40, display: 'flex', flexDirection: 'column', gap: 24}}>
            {y.slice(0, 4).map((t, i) => (
              <div key={i} style={{...vao(0.35 + i * 0.3), display: 'flex', gap: 24, alignItems: 'flex-start', fontFamily: THAN, fontWeight: 600, fontSize: 40, color: '#F5EFEA', lineHeight: 1.35}}>
                <span style={{flex: 'none', width: 54, height: 54, borderRadius: 14, background: CAM, color: '#fff', fontFamily: TIEU_DE, fontWeight: 800, fontSize: 30, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{i + 1}</span>
                <span>{t}</span>
              </div>
            ))}
          </div>
          <div style={{...vao(0.5 + Math.min(4, y.length) * 0.3), marginTop: 50, padding: '26px 34px', borderRadius: 20, border: `3px solid ${CAM2}`, fontFamily: THAN, fontSize: 36, color: '#FFE3CF', lineHeight: 1.4}}>
            <b style={{color: CAM2}}>Bài tập: </b>{baiTap}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
