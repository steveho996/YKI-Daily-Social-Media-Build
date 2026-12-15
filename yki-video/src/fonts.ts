import { continueRender, delayRender, staticFile } from "remotion";

// Font Be Vietnam Pro (OFL) được đóng gói sẵn trong public/fonts nên render không cần mạng.
export const fontFamily = "Be Vietnam Pro";

const weights: Array<[string, string]> = [
  ["400", "BeVietnamPro-Regular.ttf"],
  ["600", "BeVietnamPro-SemiBold.ttf"],
  ["800", "BeVietnamPro-ExtraBold.ttf"],
];

if (typeof document !== "undefined") {
  const handle = delayRender("Tải font Be Vietnam Pro");
  Promise.all(
    weights.map(async ([weight, file]) => {
      const face = new FontFace(fontFamily, `url('${staticFile(`fonts/${file}`)}') format('truetype')`, { weight });
      await face.load();
      document.fonts.add(face);
    }),
  )
    .then(() => continueRender(handle))
    .catch((err) => {
      console.error("Không tải được font", err);
      continueRender(handle);
    });
}
