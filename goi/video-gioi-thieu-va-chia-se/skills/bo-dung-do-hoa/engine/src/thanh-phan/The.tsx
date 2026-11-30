import React from 'react';
import {Img, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {MAU, PHONG} from '../kieu';
import {BieuTuong} from './BieuTuong';

export type TheProps = {
  x: number; y: number; w: number; h: number;
  nen?: string;            // trang | den | kem | xanh | do ... hoặc chuỗi CSS (gradient)
  tieu_de?: string; phu?: string; ma?: string;
  bieu_tuong?: string; nen_bieu_tuong?: string;
  chu_lon?: string; mau_chu?: string;
  anh?: string;            // tệp trong thư mục public
  huy_hieu?: string;       // nhãn cam nhỏ ở góc (kiểu "$$$")
  noi_bat?: boolean;       // viền xanh + chấm cấu hình
  huong?: 'duoi' | 'tren' | 'trai' | 'phai';
  xoay?: number;          // độ nghiêng nhẹ
  can?: 'giua' | 'trai';
};

const NEN: Record<string, string> = {trang: '#FFFFFF', den: '#17171A', kem: '#EDEBE3', xanh: '#2F6BF0', do: MAU.do};

// Thẻ bo góc có bóng mềm; vào bằng lò xo nhẹ từ một phía.
export const The: React.FC<TheProps> = ({x, y, w, h, nen = 'trang', tieu_de, phu, ma, bieu_tuong, nen_bieu_tuong = 'kem', chu_lon, mau_chu, anh, huy_hieu, noi_bat, huong = 'duoi', xoay = 0, can = 'giua'}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f, fps, config: {damping: 15, stiffness: 120, mass: 0.8}});
  const toi = nen === 'den' || nen === 'xanh' || nen === 'do';
  const d = (1 - p) * 70;
  const dx = huong === 'trai' ? -d : huong === 'phai' ? d : 0;
  const dy = huong === 'duoi' ? d : huong === 'tren' ? -d : 0;
  return (
    <div
      style={{
        position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: 30,
        background: NEN[nen] ?? nen, overflow: 'visible', opacity: Math.min(1, p * 2),
        transform: `translate(${dx}px, ${dy}px) scale(${0.9 + 0.1 * p}) rotate(${xoay}deg)`,
        boxShadow: '0 28px 64px rgba(40,25,10,0.16), 0 2px 6px rgba(0,0,0,0.06)',
        border: noi_bat ? `3px solid ${MAU.xanh}` : `1px solid ${toi ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.06)'}`,
        display: 'flex', flexDirection: 'column', alignItems: can === 'giua' ? 'center' : 'flex-start', justifyContent: 'center',
        padding: anh ? 0 : 24, gap: 10, boxSizing: 'border-box',
      }}
    >
      {anh && <Img src={staticFile(anh)} style={{width: '100%', height: '100%', objectFit: 'cover', borderRadius: 28}} />}
      {!anh && bieu_tuong && <BieuTuong ten={bieu_tuong} co={Math.min(h * 0.42, 120)} nen={nen_bieu_tuong} vao={false} />}
      {!anh && ma && <div style={{fontFamily: PHONG.mono, fontSize: 22, letterSpacing: 2, color: MAU.do}}>{ma}</div>}
      {!anh && chu_lon && <div style={{fontFamily: PHONG.sans, fontWeight: 800, fontSize: Math.min(h * 0.4, 120, (w - 56) / (chu_lon.length * 0.66)), letterSpacing: '-0.03em', lineHeight: 1.25, color: mau_chu ?? (toi ? '#fff' : MAU.muc)}}>{chu_lon}</div>}
      {!anh && tieu_de && <div style={{fontFamily: PHONG.sans, fontWeight: 700, fontSize: Math.min(34, (w - 48) / (Math.max(1, tieu_de.length) * 0.58)), lineHeight: 1.3, color: toi ? '#fff' : MAU.muc, textAlign: can === 'giua' ? 'center' : 'left'}}>{tieu_de}</div>}
      {!anh && phu && <div style={{fontFamily: PHONG.sans, fontWeight: 400, fontSize: 28, lineHeight: 1.3, color: toi ? '#B9B7B0' : MAU.xam, textAlign: can === 'giua' ? 'center' : 'left'}}>{phu}</div>}
      {huy_hieu && (
        <div style={{position: 'absolute', right: -18, top: -22, background: MAU.cam, color: '#fff', fontFamily: PHONG.sans, fontWeight: 800, fontSize: 28, padding: '8px 18px', borderRadius: 14, transform: 'rotate(8deg)', boxShadow: '0 10px 24px rgba(232,98,44,0.4)'}}>{huy_hieu}</div>
      )}
      {noi_bat && <div style={{position: 'absolute', right: -16, top: -16, width: 44, height: 44, borderRadius: 22, background: MAU.xanh, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><BieuTuong ten="Settings" co={26} nen="khong" mau="#fff" vao={false} /></div>}
    </div>
  );
};
