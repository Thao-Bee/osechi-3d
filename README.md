# Osechi 3D

Website 3D giới thiệu osechi, mâm cỗ năm mới của Nhật. Người xem ngắm ba hộp đầy món, chọn một hộp, lấy từng món ra đặt lên đĩa, xoay, nhìn gần, rồi xem món đó "nói" lời chúc của mình trong một bong bóng có tranh minh họa, bằng tiếng Nhật, tiếng Việt hoặc tiếng Anh.

An interactive 3D showcase of osechi in Japanese, Vietnamese and English. Static site, no build step: serve the folder as is. English notes are at the end.

## Đưa lên GitHub Pages

1. Tạo một repository mới trên GitHub, chọn **Public**.
2. Mở repository, chọn **Add file > Upload files**, kéo toàn bộ nội dung bên trong thư mục này vào (kể cả `index.html` và các thư mục con), rồi bấm **Commit changes**.
3. Vào **Settings > Pages**. Ở **Source** chọn **Deploy from a branch**, chọn nhánh `main`, thư mục `/ (root)`, rồi bấm **Save**.
4. Đợi GitHub đăng xong. Địa chỉ trang hiện ngay trên màn hình **Settings > Pages**.

Thư mục `tools/` chỉ để dựng lại mô hình. Bỏ nó đi thì trang vẫn chạy.

## Tạo mã QR

Mở `qr.html` trên chính địa chỉ đã đăng (thêm `qr.html` vào cuối địa chỉ trang). Trang tự điền địa chỉ thật và cho tải mã dạng PNG, SVG hoặc in thành thẻ. Hãy quét thử bằng điện thoại trước khi in.

Mã QR có thể dẫn thẳng tới một món: thêm `#` và tên món vào cuối địa chỉ, ví dụ `#ebi`. Thêm `?lang=ja`, `?lang=vi` hoặc `?lang=en` trước dấu `#` để chọn sẵn ngôn ngữ. Nếu không chọn, trang theo ngôn ngữ của điện thoại.

## Xem thử trên máy

Trang cần chạy qua một máy chủ nhỏ, mở thẳng tệp `index.html` thì trình duyệt sẽ chặn mô hình 3D:

```
python3 -m http.server 8000
```

Sau đó mở `http://localhost:8000`.

## Sửa nội dung

| Muốn sửa | Tệp |
| --- | --- |
| Tên món, lời chúc, câu ngắn trong bong bóng (`k`), ý nghĩa đầy đủ, nguồn tham khảo (cả 3 ngôn ngữ) | `js/text.js` |
| Tranh minh họa trong bong bóng | `assets/story/` (màu bong bóng và cách cử động ở `js/story.js`, hình gốc vẽ bằng mã trong `tools/story/`) |
| Mức nặng nhẹ cho máy tính, điện thoại và khi máy thiếu bộ nhớ | `js/level.js` |
| Vị trí từng món trong hộp | `js/layout.js` |
| Màu sắc, chữ, bố cục | `css/style.css` |
| Chất liệu, độ bóng, mặt bàn gỗ | `js/looks.js` |
| Đèn phản chiếu (phải tính lại ánh sáng nếu đổi) | `js/rig.js` |
| Chuyển động, góc nhìn | `js/world.js` |

Bộ chữ trong `fonts/` đã được cắt gọn, chỉ gồm những ký tự trang đang dùng. Nếu thêm chữ Hán mới, chạy lại `tools/models/fonts.py`, nếu không chữ đó sẽ hiện bằng phông của máy.

## 18 món

| Tầng | Món |
| --- | --- |
| 1 | tazukuri, datemaki, konbumaki, kazunoko, kuromame, kurikinton, kamaboko |
| 2 | ebi, buri, namasu, kinkan |
| 3 | renkon, satoimo, kuwai, ninjin, shiitake, gobo, kinusaya |

Cách xếp hộp khác nhau theo vùng và gia đình. Đây là một ví dụ của kiểu ba tầng.

## Nguồn của phần ý nghĩa

Nội dung được viết lại bằng lời riêng, dựa trên các trang sau, đọc ngày 31/12/2026:

- 農林水産省: https://www.maff.go.jp/j/keikaku/syokubunka/culture/wagohan/articles/2212/spe12_03.html
- 農林水産省: https://www.maff.go.jp/j/keikaku/syokubunka/oishiiwashoku/article/82/index.html
- 髙島屋: https://www.takashimaya.co.jp/shopping/gift/story/A15855/612905
- アイリスオーヤマ: https://www.irisohyama.co.jp/plusoneday/cuisine/33
- デリッシュキッチン: https://delishkitchen.tv/articles/1837
- るるぶKids: https://kids.rurubu.jp/article/217494/

Ý nghĩa của datemaki được giải thích khác nhau tùy nguồn, trang có ghi cả hai cách.

## Bản quyền

Toàn bộ mô hình, bề mặt và hình ảnh món ăn được dựng mới cho trang này. Không dùng ảnh hay mô hình của người khác.

Phần mềm và phông chữ đi kèm:

- three.js (MIT), meshoptimizer (MIT): giấy phép trong `vendor/`
- qrcode-generator (MIT): ghi trong `vendor/qrcode.js`
- Shippori Mincho B1, Noto Serif Display, Zen Kaku Gothic New, Be Vietnam Pro (SIL Open Font License 1.1): giấy phép trong `fonts/`

## English notes

- Plain HTML, CSS and JavaScript modules with three.js. No build step. Host the folder on any static host; all paths are relative.
- Phones and tablets get lighter models (`models/lite`) and only fetch sharp maps (`models/maps`) for the dish on the plate; computers do so for the open box. Pictures are decoded one at a time and released after upload. If the page dies or loses its graphics context, the next start is one level lighter (`js/level.js`; `?q=0` to `?q=3` forces a level). `tools/shot/mem.mjs` measures what is held: about 150 MB at the peak on a phone.
- Needs WebGL 2. Without it, the page becomes an illustrated list with the same texts (try `?flat`).
- `qr.html` makes the QR code from the address it is opened at.
- `tools/models/v3` holds the Blender Python scripts (`pip install bpy numpy scipy scikit-image trimesh embreex numba xatlas pillow fonttools brotli`). One file per dish sculpts closed, dense pieces (`gen.py name k`). `sets.py name` lets the pieces fall and come to rest on each other with a contact solver (`rest.py`). `web3.py name` makes a light mesh, path traces colour and light into one picture and writes the model. `box3.py lay 1|2|3` puts a tier together, drops and drapes the garnish and lists every pair that still shares space; `box3.py bake 1|2|3` lights the tier. The files above it hold the shared parts: box, lid (`tiers2.py lid`), lights, table wood. `tools/npm` compresses the models and bundles the used parts of three.js. `tools/shot` holds the browser checks and the dish pictures. Set `OSECHI` to a work folder that holds the files of `tools/models`, a `site` folder with this site, and an `out/raw` folder.
