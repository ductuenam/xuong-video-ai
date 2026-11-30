import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {MAU} from '../kieu';
import {NET} from './netBieuTuong';

// Nét của bộ lucide (giấy phép ISC, xem netBieuTuong.ts), vẽ thẳng bằng SVG nên không cần thêm thư viện. `ten` phải có trong NET.
const Ve: React.FC<{ten: string; size: number; color: string; strokeWidth: number; style?: React.CSSProperties}> = ({ten, size, color, strokeWidth, style}) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round" style={style}>
    {(NET[ten] ?? NET.Circle).map(([the, thuoc], i) => React.createElement(the, {...thuoc, key: i}))}
  </svg>
);

const NEN: Record<string, {bg: string; fg: string}> = {
  den: {bg: '#1C1C1E', fg: MAU.cam},
  xanh: {bg: '#2F6BF0', fg: '#FFFFFF'},
  trang: {bg: '#FFFFFF', fg: MAU.muc},
  cam: {bg: MAU.cam, fg: '#FFFFFF'},
  luc: {bg: '#DDF3E8', fg: MAU.luc},
  ngoc: {bg: '#E6F8F3', fg: '#14B890'},
  kem: {bg: '#EDEBE3', fg: MAU.muc},
  xanhnhat: {bg: '#E4ECFF', fg: '#2F6BF0'},
};

export type BieuTuongProps = {ten: string; co?: number; nen?: string; mau?: string; xoay?: number; vao?: boolean; net?: number; do_bong?: number};

// Biểu tượng trong ô bo góc (kiểu biểu tượng ứng dụng). nen="khong" thì chỉ vẽ nét.
export const BieuTuong: React.FC<BieuTuongProps> = ({ten, co = 120, nen = 'trang', mau, xoay = 0, vao = true, net = 2, do_bong = 1}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const k = NEN[nen];
  const s = vao ? spring({frame: f, fps, config: {damping: 13, stiffness: 140, mass: 0.7}}) : 1;
  if (!k) {
    return <Ve ten={ten} size={co} color={mau ?? MAU.muc} strokeWidth={net} style={{transform: `scale(${s}) rotate(${f * xoay}deg)`}} />;
  }
  return (
    <div
      style={{
        width: co, height: co, borderRadius: co * 0.27, background: k.bg,
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        transform: `scale(${s})`,
        boxShadow: `0 ${co * 0.16}px ${co * 0.4}px rgba(30,20,10,${0.18 * do_bong}), 0 2px 6px rgba(0,0,0,${0.07 * do_bong})`,
      }}
    >
      <Ve ten={ten} size={co * 0.5} color={mau ?? k.fg} strokeWidth={net} style={{transform: `rotate(${f * xoay}deg)`}} />
    </div>
  );
};
