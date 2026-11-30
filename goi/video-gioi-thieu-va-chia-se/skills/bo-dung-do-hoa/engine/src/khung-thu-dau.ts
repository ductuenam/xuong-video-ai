import type {BangProps} from './DoHoa';

// Khung thử dấu: chữ có dấu chồng cao nhất (Ể Ẩ Ỗ Ổ Ặ Ờ Ữ...), in hoa và in thường, cho từng thành phần chữ.
// Dựng: node scripts/dung.mjs --id KiemDau --public <thư mục bất kỳ> --ra <thư mục ảnh> --khung 60,150 (khung 60 = chữ trên nền kem, 150 = thẻ/sơ đồ trên nền đen)
// Mở ảnh xem: mọi dấu phải nằm trọn trong hộp/dòng của nó, không bị cắt, không bị che.
const HOA = 'ỂẨỖỔỆẶỜỮ';
const THUONG = 'ể ẩ ỗ ổ ệ ặ ờ ữ';

const dong = (k: string, co: number) => ({co, tu: [{t: HOA, k, tu: 0}, {t: THUONG, k, tu: 0}]});

export const bangKiemDau: BangProps = {
  giay: 6,
  canh: [
    {
      id: 'tieu-de-kem', tu: 0, den: 3, nen: 'kem', troi: 0,
      lop: [
        {loai: 'tieu-de', y: 60, h: 1100, nhip: 0,
         dong: [dong('dam', 70), dong('serif', 70), dong('cam', 70), dong('xanh', 70), dong('lon', 70), dong('nhe', 70), dong('thuong', 70), dong('cam-serif', 70)]},
        {loai: 'tieu-de', y: 1180, h: 200, hieu_ung: 'mat-na', nhip: 0, dong: [{co: 100, tu: [{t: 'CHUYỂN ĐỘNG', k: 'lon', tu: 0}]}]},
        {loai: 'tieu-de', y: 1400, h: 200, nhip: 0, dong: [{co: 76, can: 'trai', tu: [{t: 'LÀM ĐỒ HỌA CHUYỂN ĐỘNG', k: 'hop', tu: 0}]}]},
        {loai: 'tieu-de', y: 1560, h: 200, nhip: 0, dong: [{co: 70, tu: [{t: 'ỂỖỔẨỆ ĐỒ HỌA', k: 'hop-do', tu: 0}]}]},
        {loai: 'tieu-de', y: 1720, h: 160, nhip: 0, dong: [{co: 70, tu: [{t: 'một dòng rất dài nên tự thu cỡ chữ để không tràn ra hai mép khung hình', k: 'dam', tu: 0}]}]},
      ],
    },
    {
      id: 'thanh-phan-den', tu: 3, den: 6, nen: 'den', troi: 0, chuyen: 'cat',
      lop: [
        {loai: 'phu-de', y: 60, nhan: 'BẰNG CHỨNG · ỂẨỖỔỆ', kieu: 'toi', chu: ['ỂẨỖỔỆ ể ẩ ỗ ổ ệ', {t: 'ặờữ', k: 'cam'}]},
        {loai: 'phu-de', y: 280, nhan: 'ỂẨỖỔỆ · NHÃN', kieu: 'sang', chu: ['ỂẨỖỔỆ ể ẩ ỗ ổ ệ ặ ờ ữ ỗ ổ ể ẩ ỗ ổ ệ ặ ờ ữ', {t: 'rất dài', k: 'cam'}]},
        {loai: 'the', x: 60, y: 560, w: 460, h: 220, nen: 'trang', tieu_de: 'ỂẨỖỔỆ ể ẩ', phu: 'ặ ờ ữ ỗ ổ'},
        {loai: 'the', x: 560, y: 560, w: 460, h: 220, nen: 'kem', chu_lon: 'ỂỖỔ'},
        {loai: 'trich-dan', x: 60, y: 830, w: 960, ten: 'ỂẨỖỔỆ', phu: 'ể ẩ ỗ ổ ệ', van_ban: 'ỂẨỖỔỆ ể ẩ ỗ ổ ệ ặ ờ ữ', go_tu: 0, toc_do: 400, co: 42},
        {loai: 'so-do', toi: true,
         nut: [
           {id: 'a', x: 60, y: 1290, w: 300, h: 120, loai: 'hop', nhan: 'Ý TƯỞNG ỂỖ', phu: 'LỜI GIAO VIỆC', tu: 0},
           {id: 'b', x: 420, y: 1230, w: 600, h: 210, loai: 'the-den', ma: 'Ể · MÔ HÌNH TẠO ẢNH', tieu: 'Ảnh và video do AI sinh ỂỖ', mo_ta: 'AI xếp chuyển động lên trên', tu: 0},
           {id: 'c', x: 60, y: 1560, w: 180, h: 230, bieu_tuong: 'Asterisk', nen: 'den', nhan: 'Ể Ổ Ữ', tu: 0},
         ],
         noi: []},
        {loai: 'so-dem', y: 1620, so: 100, tu_giay: 0, dai: 0.01, co: 200, hau_to: 'ỂỖổ'},
      ],
    },
  ],
};
