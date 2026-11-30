import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {DoHoa, type BangProps} from './DoHoa';
import {FPS, H, W} from './kieu';

// Mã khung hình giữ tên "MoHinh" để dùng lại nguyên các bước chụp ảnh mẫu, xuất hình của video-ngan-nguoi-noi.
const Goc: React.FC = () => (
  <Composition
    id="MoHinh"
    component={DoHoa}
    width={W}
    height={H}
    fps={FPS}
    durationInFrames={FPS}
    defaultProps={{giay: 1, mau: {}, canh: [], phuDe: [], phuDeY: 1390} as unknown as BangProps}
    calculateMetadata={({props}) => ({durationInFrames: Math.max(1, Math.floor(props.giay * FPS))})}
  />
);

registerRoot(Goc);
