import React from 'react';
import {Composition, getInputProps} from 'remotion';
import {BaiProps, soKhungThan, ThanBai} from './BaiHoc';

const mau: BaiProps = {
  khoa: 'Tên khóa học', so: '00', ten: 'Bài mẫu', lech: 0, batDau: 0, ketThuc: 5,
  buoc: [], duong: [], bam: [], khoanh: [], phong: [], tongKet: {y: ['Ý 1'], baiTap: 'Bài tập'},
};

export const RemotionRoot: React.FC = () => {
  const p = {...mau, ...(getInputProps() as Partial<BaiProps>)} as BaiProps;
  return (
    <Composition id="ThanBai" component={ThanBai} width={1920} height={1080} fps={30}
      durationInFrames={soKhungThan(p)} defaultProps={p} />
  );
};
