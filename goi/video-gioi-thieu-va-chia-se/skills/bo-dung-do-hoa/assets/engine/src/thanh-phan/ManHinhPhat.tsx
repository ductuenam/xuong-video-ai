import React from 'react';
import {Img, Loop, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {MAU, PHONG, ease} from '../kieu';

export type Camera = {g: number; zoom: number; cx: number; cy: number}; // g = giây; cx,cy = tâm nhìn 0..1 trên tư liệu
export type ManHinhProps = {
  x: number; y: number; w: number; h: number;
  nguon: string;                    // tệp video/ảnh trong thư mục public
  kieu?: 'video' | 'anh';
  khung?: 'cua-so' | 'dien-thoai' | 'khong';
  tu_giay?: number;                 // bắt đầu phát từ giây thứ mấy của tư liệu
  vua?: 'cover' | 'contain';
  camera?: Camera[];                // đẩy cận / lia tới một vùng
  huong?: 'duoi' | 'tren' | 'trai' | 'phai' | 'giua';
  nen_trong?: string;               // màu nền khi tư liệu không phủ kín
  huy_hieu?: string;
  troi?: boolean;                   // lơ lửng nhẹ
  toc_do?: number;                  // tốc độ phát (0,7 = chậm lại để kéo dài clip ngắn; không dưới 0,6)
  lap?: number;                     // độ dài đoạn lặp (giây tư liệu): hết đoạn thì phát lại từ đầu, không đứng hình
};

// Vùng nhìn: phóng + tịnh tiến để tâm (cx,cy) ra giữa, không bao giờ lộ ra ngoài mép tư liệu.
export const ZoomAnh: React.FC<{w: number; h: number; camera?: Camera[]; children: React.ReactNode}> = ({w, h, camera, children}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ks = camera && camera.length ? camera : [{g: 0, zoom: 1, cx: 0.5, cy: 0.5}];
  const t = f / fps;
  const nd = (k: 'zoom' | 'cx' | 'cy') =>
    interpolate(t, ks.map((c) => c.g), ks.map((c) => c[k]), {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease.qua});
  const z = Math.max(1, nd('zoom'));
  const cx = Math.min(1 - 0.5 / z, Math.max(0.5 / z, nd('cx')));
  const cy = Math.min(1 - 0.5 / z, Math.max(0.5 / z, nd('cy')));
  return (
    <div style={{width: w, height: h, overflow: 'hidden', position: 'relative'}}>
      <div style={{width: w, height: h, transformOrigin: `${cx * 100}% ${cy * 100}%`, transform: `translate(${(0.5 - cx) * w}px, ${(0.5 - cy) * h}px) scale(${z})`}}>{children}</div>
    </div>
  );
};

// Cửa sổ / điện thoại đang phát một đoạn tư liệu (ví dụ quay màn hình, video của người khác).
export const ManHinhPhat: React.FC<ManHinhProps> = ({x, y, w, h, nguon, kieu = 'video', khung = 'cua-so', tu_giay = 0, vua = 'cover', camera, huong = 'duoi', nen_trong = '#000', huy_hieu, troi = true, toc_do = 1, lap}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f, fps, config: {damping: 16, stiffness: 110, mass: 0.9}});
  const d = (1 - p) * 120;
  const dx = huong === 'trai' ? -d : huong === 'phai' ? d : 0;
  const dy = huong === 'duoi' ? d : huong === 'tren' ? -d : 0;
  const bay = troi ? Math.sin(f / 38) * 5 : 0;
  const vien = khung === 'dien-thoai' ? 14 : khung === 'cua-so' ? 9 : 0;
  const bk = khung === 'dien-thoai' ? 64 : khung === 'cua-so' ? 32 : 28;
  const iw = w - vien * 2;
  const ih = h - vien * 2;
  const mau = khung === 'dien-thoai' ? '#0B0B0D' : '#FFFFFF';
  const vid = (
    <OffthreadVideo src={staticFile(nguon)} muted trimBefore={Math.round(tu_giay * fps)} playbackRate={toc_do} style={{width: iw, height: ih, objectFit: vua, background: nen_trong}} />
  );
  const noiDung = (
    <ZoomAnh w={iw} h={ih} camera={camera}>
      {kieu === 'anh' ? (
        <Img src={staticFile(nguon)} style={{width: iw, height: ih, objectFit: vua}} />
      ) : lap ? (
        <Loop durationInFrames={Math.max(1, Math.round((lap * fps) / toc_do))}>{vid}</Loop>
      ) : (
        vid
      )}
    </ZoomAnh>
  );
  return (
    <div
      style={{
        position: 'absolute', left: x, top: y, width: w, height: h, opacity: Math.min(1, p * 2.2),
        transform: `translate(${dx}px, ${dy + bay}px) scale(${0.92 + 0.08 * p})`,
      }}
    >
      <div style={{width: w, height: h, borderRadius: bk + vien, background: mau, padding: vien, boxSizing: 'border-box', boxShadow: '0 40px 90px rgba(40,25,10,0.28), 0 3px 10px rgba(0,0,0,0.1)', position: 'relative'}}>
        <div style={{width: iw, height: ih, borderRadius: bk, overflow: 'hidden', background: nen_trong}}>{noiDung}</div>
        {khung === 'dien-thoai' && <div style={{position: 'absolute', top: vien + 14, left: '50%', width: 120, height: 34, marginLeft: -60, borderRadius: 17, background: '#000'}} />}
      </div>
      {huy_hieu && (
        <div style={{position: 'absolute', right: -14, top: -24, background: MAU.cam, color: '#fff', fontFamily: PHONG.sans, fontWeight: 800, fontSize: 30, padding: '8px 20px', borderRadius: 14, transform: 'rotate(7deg)', boxShadow: '0 10px 24px rgba(232,98,44,0.4)'}}>{huy_hieu}</div>
      )}
    </div>
  );
};
