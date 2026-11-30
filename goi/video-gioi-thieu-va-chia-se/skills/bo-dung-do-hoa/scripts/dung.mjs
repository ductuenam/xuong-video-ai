// Dựng đồ họa hướng dẫn từ bảng cảnh (bang.json).
// Thường gọi qua lam_video.py, script đó lo chép mã hình, dọn thư mục tạm và kiểm bảng.
//   node dung.mjs --engine <bộ dựng đã cài> --src src-do-hoa --bang <bang.json> --public <thư mục tư liệu> --ra <tệp.mp4|thư mục ảnh> [--khung 30,90,...] [--concurrency 2]
// --khung: chỉ xuất các khung ảnh (jpg) vào thư mục --ra; không có --khung thì dựng video (không tiếng; ghép tiếng bằng ffmpeg).
import {createRequire} from 'node:module';
import path from 'node:path';
import fs from 'node:fs';

const arg = (k, d) => {
  const i = process.argv.indexOf('--' + k);
  return i > 0 ? process.argv[i + 1] : d;
};
// Dùng bộ dựng đã cài của xưởng. Hai phần bundler, renderer đi kèm @remotion/cli, không phải cài thêm.
const engine = path.resolve(arg('engine'));
const req = createRequire(path.join(engine, 'package.json'));
const lay = (ten) => {
  try { return req(ten); } catch { return createRequire(req.resolve('@remotion/cli/package.json'))(ten); }
};
const {bundle} = lay('@remotion/bundler');
const {renderFrames, renderMedia, renderStill, selectComposition} = lay('@remotion/renderer');
const id = arg('id', 'DoHoa'); // DoHoa = dựng theo bảng; KiemDau = khung thử dấu (không cần --bang)
const pub = path.resolve(arg('public'));
const ra = path.resolve(arg('ra'));
const khung = arg('khung');
const conc = Number(arg('concurrency', '2'));
// Máy thiếu bộ nhớ: --cache-mb hạn chế bộ đệm đọc video nền (OffthreadVideo), mặc định để Remotion tự chọn.
const cacheMb = Number(arg('cache-mb', '0'));
const boNho = cacheMb > 0 ? {offthreadVideoCacheSizeInBytes: cacheMb * 1024 * 1024} : {};
const bang = id === 'DoHoa' ? JSON.parse(fs.readFileSync(path.resolve(arg('bang')), 'utf8')) : {};
// Chạy trong thư mục engine (sau khi đã đổi các đường dẫn sang tuyệt đối) để trình duyệt ngầm của
// Remotion tải vào node_modules/.remotion, không rơi vào thư mục kho.
process.chdir(engine);

const bundled = await bundle({entryPoint: path.join(engine, arg('src', 'src-do-hoa'), 'index.ts'), publicDir: pub});
// Cổng riêng, để không đụng máy chủ khác đang chiếm 3000 trên máy.
const port = Number(arg('port', '3917'));
const comp = await selectComposition({serveUrl: bundled, id, inputProps: bang, port});

if (khung) {
  fs.mkdirSync(ra, {recursive: true});
  for (const k of khung.split(',')) {
    const out = path.join(ra, `khung_${String(k).padStart(5, '0')}.jpg`);
    await renderStill({composition: comp, serveUrl: bundled, output: out, frame: Number(k), inputProps: bang, port, imageFormat: 'jpeg', jpegQuality: 95});
    console.log('khung', k, out);
  }
} else if (process.argv.includes('--chuoi-anh')) {
  // --chuoi-anh: ghi chuỗi ảnh jpeg vào thư mục --ra, rồi tự ghép bằng ffmpeg (khi máy không đủ bộ nhớ cho bộ mã hóa của Remotion):
  //   ffmpeg -framerate 30 -i <ra>/element-%04d.jpeg -c:v libx264 -crf 14 -pix_fmt yuv420p hinh.mp4
  fs.mkdirSync(ra, {recursive: true});
  await renderFrames({
    composition: comp, serveUrl: bundled, outputDir: ra, inputProps: bang, port, imageFormat: 'jpeg', jpegQuality: 95,
    concurrency: conc, ...boNho,
    // --doan a,b: chỉ dựng lại khung a..b (khi chỉ đổi một ảnh/đoạn); tên tệp vẫn theo số khung gốc
    frameRange: arg('doan') ? arg('doan').split(',').map(Number) : null,
    onFrameUpdate: (n) => { if (n % 60 === 0) process.stdout.write(`\r${n}/${comp.durationInFrames}`); },
  });
  console.log('\nxong', ra);
} else {
  fs.mkdirSync(path.dirname(ra), {recursive: true});
  await renderMedia({
    composition: comp, serveUrl: bundled, outputLocation: ra, codec: 'h264', inputProps: bang, port,
    concurrency: conc, ...boNho, crf: 16, pixelFormat: 'yuv420p', imageFormat: 'jpeg', jpegQuality: 95,
    onProgress: ({progress}) => { if (Math.round(progress * 1000) % 50 === 0) process.stdout.write(`\r${(progress * 100).toFixed(1)}%`); },
  });
  console.log('\nxong', ra);
}
