import React from 'react';
import {Easing, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {H, W} from '../kieu';

// Một đoạn khung hình của video nền: từ giây `tu` đến `den` (tính từ đầu lớp), phóng z0 -> z1 (đẩy máy rất chậm).
// mat = vị trí mắt mong muốn theo chiều cao khung (0..1), dùng khi cận mặt để cắt bớt trần nhà; không khai thì giữ khung gốc.
// neo = 'tren': neo mép TRÊN của video vào mép trên khung, phần dưới bị cắt ra ngoài (dùng khi có vật lọt vào góc dưới khung).
export type DoanNen = {tu: number; den: number; z0: number; z1?: number; mat?: number; cx?: number; neo?: 'tren'};

export type NenVideoProps = {
  nguon: string;          // tệp video trong thư mục public (đã cắt, chỉnh màu, 1080x1920)
  tu_giay?: number;       // bắt đầu phát từ giây thứ mấy của tệp
  doan: DoanNen[];        // khung hình theo từng đoạn; chuyển đoạn là cắt thẳng (không hiệu ứng)
  mat_goc?: number;       // vị trí mắt trong video gốc theo chiều cao (mặc định 0,54)
  cx_goc?: number;        // vị trí tâm mặt theo chiều ngang (mặc định 0,5)
};

const kep = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));

// Video nền toàn khung, mặc định khóa mắt/mặt: phóng tối đa theo `doan`, không bao giờ lộ ra ngoài mép video.
export const NenVideo: React.FC<NenVideoProps> = ({nguon, tu_giay = 0, doan, mat_goc = 0.54, cx_goc = 0.5}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const d = doan.find((x) => t >= x.tu && t < x.den) ?? doan[doan.length - 1];
  const p = d.den > d.tu ? kep((t - d.tu) / (d.den - d.tu), 0, 1) : 0;
  const z = Math.max(1, d.z0 + ((d.z1 ?? d.z0) - d.z0) * p);
  const cy = d.neo === 'tren' ? 0.5 / z : d.mat === undefined ? 0.5 : kep(mat_goc - d.mat / z + 0.5 / z, 0.5 / z, 1 - 0.5 / z);
  const cx = kep(d.cx ?? cx_goc, 0.5 / z, 1 - 0.5 / z);
  const x0 = (cx - 0.5 / z) * W;
  const y0 = (cy - 0.5 / z) * H;
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, overflow: 'hidden', background: '#000'}}>
      <div style={{width: W, height: H, transformOrigin: '0 0', transform: `scale(${z}) translate(${-x0}px, ${-y0}px)`}}>
        <OffthreadVideo src={staticFile(nguon)} muted trimBefore={Math.round(tu_giay * fps)} style={{width: W, height: H, objectFit: 'cover'}} />
      </div>
    </div>
  );
};

export type NenAnhProps = {
  anh: string;            // tệp ảnh trong thư mục public
  z0?: number; z1?: number; // đẩy máy rất chậm (tối đa 1,04 so với khung phủ kín)
  fx?: number; fy?: number; // điểm giữ trong khung lúc bắt đầu (0..1)
  fx1?: number; fy1?: number; // điểm giữ lúc kết thúc: khác fx/fy thì lia chậm từ điểm đầu sang điểm cuối
  toi?: number;           // 0..1: hạ sáng ảnh để chữ đặt lên vẫn đọc được
};

// Ảnh thật phủ kín khung (cắt vừa khung dọc), chèn thay video trong vài giây; vào/ra bằng cắt thẳng.
// Ảnh nên được chuẩn bị sẵn cao đúng 1920 px (phóng/thu thật ở khâu chuẩn bị) để lia không phải phóng thêm.
export const NenAnh: React.FC<NenAnhProps> = ({anh, z0 = 1, z1 = 1.04, fx = 0.5, fy = 0.5, fx1, fy1, toi = 0}) => {
  const f = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const r = [0, Math.max(1, durationInFrames - 1)];
  const z = interpolate(f, r, [z0, z1], {extrapolateRight: 'clamp'});
  const lia = (a: number, b: number | undefined) => interpolate(f, r, [a, b ?? a], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.quad)});
  const px = lia(fx, fx1);
  const py = lia(fy, fy1);
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, overflow: 'hidden', background: '#000'}}>
      <Img
        src={staticFile(anh)}
        style={{width: W, height: H, objectFit: 'cover', objectPosition: `${px * 100}% ${py * 100}%`, transformOrigin: `${px * 100}% ${py * 100}%`, transform: `scale(${z})`, filter: toi ? `brightness(${1 - toi})` : undefined}}
      />
    </div>
  );
};
