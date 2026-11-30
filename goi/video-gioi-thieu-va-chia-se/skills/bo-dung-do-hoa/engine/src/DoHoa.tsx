import React from 'react';
import {AbsoluteFill, Sequence} from 'remotion';
import {CacBuoc, Chu, PhuDe, So, SoSanh, type DongPhuDe} from './Lop';
import {Nen, type NenProps} from './Nen';
import {FPS, type Mau} from './kieu';

export type LopBang = {loai: string; tu: number; den: number; [k: string]: any};
export type CanhBang = NenProps & {tu: number; den: number; phu_de: boolean; lop: LopBang[]};
export type BangProps = {giay: number; mau: Mau; canh: CanhBang[]; phuDe: DongPhuDe[]; phuDeY: number};

const LOAI: Record<string, React.FC<any>> = {'chu': Chu, 'so': So, 'cac-buoc': CacBuoc, 'so-sanh': SoSanh};
const khung = (s: number) => Math.round(s * FPS);

// Bảng cảnh do scripts/lap_bang.py lập. Cảnh: giây của cả video; lớp: giây tính từ đầu cảnh. Đổi cảnh là cắt thẳng.
export const DoHoa: React.FC<BangProps> = ({canh, mau, phuDe, phuDeY}) => (
  <AbsoluteFill style={{background: '#000'}}>
    {canh.map((c, i) => (
      <Sequence key={i} from={khung(c.tu)} durationInFrames={Math.max(1, khung(c.den) - khung(c.tu))}>
        <Nen nen={c.nen} tep={c.tep} tu_giay={c.tu_giay} fx={c.fx} fy={c.fy} nhan_ai={c.nhan_ai} mau={mau} />
        {c.lop.map(({loai, tu, den, ...r}, k) => {
          const C = LOAI[loai];
          if (!C) throw new Error(`Loại lớp không có: ${loai}`);
          return (
            <Sequence key={k} from={khung(tu)} durationInFrames={Math.max(1, khung(den) - khung(tu))}>
              <C {...r} mau={mau} trenHinh={c.nen !== 'mau'} />
            </Sequence>
          );
        })}
      </Sequence>
    ))}
    <PhuDe dong={phuDe} y={phuDeY} mau={mau} canh={canh.map((c) => ({tu: c.tu, den: c.den, trenHinh: c.nen !== 'mau', phu_de: c.phu_de}))} />
  </AbsoluteFill>
);
