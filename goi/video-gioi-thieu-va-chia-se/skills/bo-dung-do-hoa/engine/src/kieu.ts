import {Easing, interpolate} from 'remotion';
import {loadFont} from '@remotion/google-fonts/BeVietnamPro';

// Be Vietnam Pro có đủ dấu tiếng Việt.
export const PHONG = loadFont('normal', {weights: ['500', '700', '800'], subsets: ['vietnamese', 'latin'], ignoreTooManyRequestsWarning: true}).fontFamily;

export const FPS = 30;
export const W = 1080;
export const H = 1920;

// Bảng màu lấy từ phong-cach/*.json (màu nhấn có thể thay bằng màu thương hiệu của học viên).
export type Mau = {nen: string; nen_2: string; muc: string; phu: string; the: string; nhan: string; nhan_tren_hinh: string};

// Bóng gọn và đậm để chữ đặt trên video, ảnh vẫn đọc được mà không phải phủ tối hình.
export const BONG = '0 2px 8px rgba(0,0,0,0.75), 0 1px 2px rgba(0,0,0,0.9)';

export const ease = {
  ra: Easing.bezier(0.16, 1, 0.3, 1),
  qua: Easing.bezier(0.65, 0, 0.35, 1),
};

// Tiến độ 0..1 của chuyển động bắt đầu ở khung `tu`, dài `dai` khung.
export const tien = (f: number, tu: number, dai: number, e: (t: number) => number = ease.ra) =>
  interpolate(f, [tu, tu + Math.max(1, dai)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});

// Cỡ chữ vừa bề rộng (ước hơi dư). lap_bang.py đã chặn chữ quá dài nên không thu nhỏ quá mức.
export const coVua = (chu: string, co: number, rong: number) => Math.min(co, rong / (Math.max(1, chu.length) * 0.6));
