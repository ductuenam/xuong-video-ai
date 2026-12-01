import {Composition, type CalculateMetadataFunction} from 'remotion';
import {DoHoa, type BangProps} from './DoHoa';
import {FPS, H, W} from './kieu';
import {bangKiemDau} from './khung-thu-dau';

// Bảng cảnh (bang.json) được truyền bằng --props=<đường dẫn>; độ dài lấy từ trường "giay".
const thoiLuong: CalculateMetadataFunction<BangProps> = ({props}) => ({
  durationInFrames: Math.max(1, Math.round(props.giay * FPS)),
});

export const RemotionRoot: React.FC = () => (
  <>
  <Composition
    id="KiemDau"
    component={DoHoa}
    width={W}
    height={H}
    fps={FPS}
    durationInFrames={FPS * 6}
    defaultProps={bangKiemDau}
  />
  <Composition
    id="DoHoa"
    component={DoHoa}
    width={W}
    height={H}
    fps={FPS}
    durationInFrames={FPS * 4}
    defaultProps={{giay: 4, canh: []} as BangProps}
    calculateMetadata={thoiLuong}
  />
  </>
);
