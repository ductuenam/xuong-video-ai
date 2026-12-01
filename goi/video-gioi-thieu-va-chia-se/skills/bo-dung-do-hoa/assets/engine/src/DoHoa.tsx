import React from 'react';
import {AbsoluteFill, Sequence, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {FPS, ease, tien} from './kieu';
import {Nen} from './thanh-phan/Nen';
import {TieuDe} from './thanh-phan/TieuDe';
import {The} from './thanh-phan/The';
import {ManHinhPhat} from './thanh-phan/ManHinhPhat';
import {SoDo} from './thanh-phan/SoDo';
import {BieuTuong} from './thanh-phan/BieuTuong';
import {BangPhuDe} from './thanh-phan/BangPhuDe';
import {TheTrichDan} from './thanh-phan/TheTrichDan';
import {BieuDoCot, CotXu, QuaCau, SoDem, SongAm} from './thanh-phan/DoHoaPhu';
import {NenAnh, NenVideo} from './thanh-phan/NenVideo';
import {PhuDeDong} from './thanh-phan/PhuDeDong';

export type Lop = {loai: string; tu?: number; den?: number; thoat?: number; [k: string]: any};
export type CanhBang = {id: string; tu: number; den: number; nen: string; nhan?: string[]; chuyen?: 'cat' | 'mo' | 'quet' | 'quet-xuong'; dich_y?: number; troi?: number; lop: Lop[]; ghi_chu?: string};
export type BangProps = {giay: number; canh: CanhBang[]};

// Khối hình đơn giản (vòng tròn đỏ, thanh màu...) — hiện bằng lò xo.
const Khoi: React.FC<{x: number; y: number; w: number; h: number; mau?: string; tron?: boolean; bo?: number; vien?: string}> = ({x, y, w, h, mau = '#fff', tron, bo = 24, vien}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f, fps, config: {damping: 15, stiffness: 100}});
  return <div style={{position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: tron ? '50%' : bo, background: mau, border: vien, transform: `scale(${p})`}} />;
};

// Biểu tượng đứng riêng: đặt theo toạ độ (x,y) góc trên trái.
const BieuTuongLop: React.FC<{x: number; y: number} & React.ComponentProps<typeof BieuTuong>> = ({x, y, ...r}) => (
  <div style={{position: 'absolute', left: x, top: y}}><BieuTuong {...r} /></div>
);

const DANH_SACH: Record<string, React.FC<any>> = {
  'tieu-de': TieuDe, the: The, 'man-hinh': ManHinhPhat, 'so-do': SoDo, 'bieu-tuong': BieuTuongLop, 'phu-de': BangPhuDe,
  'trich-dan': TheTrichDan, 'bieu-do': BieuDoCot, xu: CotXu, 'qua-cau': QuaCau, 'so-dem': SoDem, 'song-am': SongAm, khoi: Khoi,
  'nen-video': NenVideo, 'nen-anh': NenAnh, 'phu-de-dong': PhuDeDong,
};

// Một lớp: bắt đầu ở giây `tu` của cảnh, kết thúc ở `den` (mặc định tới hết cảnh), mờ dần trong `thoat` giây cuối.
const LopVe: React.FC<{l: Lop; hetCanh: number}> = ({l, hetCanh}) => {
  const C = DANH_SACH[l.loai];
  if (!C) throw new Error(`Loại lớp không có: ${l.loai}`);
  const bd = Math.round((l.tu ?? 0) * FPS);
  const kt = l.den !== undefined ? Math.round(l.den * FPS) : hetCanh;
  const {loai, tu, den, thoat, ...rest} = l;
  void loai; void tu; void den;
  return (
    <Sequence from={bd} durationInFrames={Math.max(1, kt - bd)} layout="none">
      <Thoat dai={Math.round((thoat ?? (l.den !== undefined ? 0.25 : 0)) * FPS)}><C {...rest} /></Thoat>
    </Sequence>
  );
};

const Thoat: React.FC<{dai: number; children: React.ReactNode}> = ({dai, children}) => {
  const f = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  if (dai <= 0) return <>{children}</>;
  const p = tien(f, durationInFrames - dai, dai, ease.vao);
  return <AbsoluteFill style={{opacity: 1 - p, transform: `translateY(${-p * 24}px)`, filter: `blur(${p * 6}px)`}}>{children}</AbsoluteFill>;
};

const CanhVe: React.FC<{c: CanhBang}> = ({c}) => {
  const f = useCurrentFrame();
  const het = Math.round((c.den - c.tu) * FPS);
  const ch = c.chuyen ?? 'cat';
  let st: React.CSSProperties = {};
  if (ch === 'mo') st = {opacity: tien(f, 0, 10, ease.qua)};
  if (ch === 'quet') st = {clipPath: `inset(${(1 - tien(f, 0, 14, ease.qua)) * 100}% 0 0 0)`};
  if (ch === 'quet-xuong') st = {clipPath: `inset(0 0 ${(1 - tien(f, 0, 14, ease.qua)) * 100}% 0)`};
  return (
    <AbsoluteFill style={st}>
      <Nen loai={c.nen} nhan={c.nhan} />
      {/* Máy quay trôi chậm: cả cảnh phóng nhẹ 0 -> 2% để hình không đứng yên */}
      <AbsoluteFill style={{transform: `translateY(${c.dich_y ?? 0}px) scale(${1 + (c.troi ?? 0.02) * Math.min(1, f / Math.max(1, het))})`}}>
        {c.lop.map((l, i) => <LopVe key={i} l={l} hetCanh={het + 12} />)}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const DoHoa: React.FC<BangProps> = ({canh}) => (
  <AbsoluteFill style={{background: '#000'}}>
    {canh.map((c) => (
      <Sequence key={c.id} from={Math.round(c.tu * FPS)} durationInFrames={Math.round((c.den - c.tu) * FPS) + 14} layout="none" name={c.id}>
        <CanhVe c={c} />
      </Sequence>
    ))}
  </AbsoluteFill>
);
