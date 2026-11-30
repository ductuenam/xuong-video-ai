import {Easing, interpolate} from 'remotion';
import {loadFont as loadSans} from '@remotion/google-fonts/BeVietnamPro';
import {loadFont as loadSerif} from '@remotion/google-fonts/Newsreader';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';

// Ba họ chữ đều có đủ dấu tiếng Việt (subset "vietnamese").
const sub = ['vietnamese', 'latin'] as const;
const quiet = {ignoreTooManyRequestsWarning: true};
const sans = loadSans('normal', {weights: ['400', '500', '700', '800', '900'], subsets: [...sub], ...quiet});
const serifI = loadSerif('italic', {weights: ['500'], subsets: [...sub], ...quiet});
const serifN = loadSerif('normal', {weights: ['500'], subsets: [...sub], ...quiet});
const mono = loadMono('normal', {weights: ['400', '500'], subsets: [...sub], ...quiet});

export const PHONG = {
  sans: sans.fontFamily,
  serif: serifI.fontFamily || serifN.fontFamily,
  mono: mono.fontFamily,
};
export const taiPhong = () => Promise.all([sans.waitUntilDone(), serifI.waitUntilDone(), serifN.waitUntilDone(), mono.waitUntilDone()]);

// Bảng màu: kem ấm + đen mực + một màu nhấn cam; xanh dương chỉ cho từ khóa.
export const MAU = {
  kem: '#F3F1EA',
  muc: '#141414',
  den: '#0E0E10',
  xam: '#8C8A84',
  xamSang: '#A9A79F',
  cam: '#E8622C',
  xanh: '#2456E8',
  luc: '#2E8B57',
  do: '#F04B33',
  trang: '#FFFFFF',
  vang: '#F2B134',
};

// Đường cong chuyển động: ra = vào nhanh rồi dừng mềm (mặc định), qua = đều hai đầu, nay = nảy nhẹ.
export const ease = {
  ra: Easing.bezier(0.16, 1, 0.3, 1),
  qua: Easing.bezier(0.65, 0, 0.35, 1),
  nay: Easing.bezier(0.34, 1.45, 0.64, 1),
  vao: Easing.bezier(0.7, 0, 0.84, 0),
};

// Tiến độ 0..1 của một chuyển động bắt đầu ở khung `tu`, dài `dai` khung.
export const tien = (frame: number, tu: number, dai: number, e: (t: number) => number = ease.ra) =>
  interpolate(frame, [tu, tu + Math.max(1, dai)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});

export const FPS = 30;
export const W = 1080;
export const H = 1920;
