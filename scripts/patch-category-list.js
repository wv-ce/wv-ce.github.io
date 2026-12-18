/**
 * 分类折叠面板 ID 去重补丁：
 * Fluid 主题默认的 _partials/category-list.ejs 仅以 md5(cat.name) 作为折叠面板的
 * heading-xxx / collapse-xxx ID。当不同顶层分类下存在同名子分类（如多个学科下的
 * 「理论笔记」「知识梳理」）时，DOM ID 冲突，点击一个会联动展开所有同名子分类。
 *
 * 在 generateBefore 阶段用 hexo.theme.setView 将 md5(cat.name) 替换为
 * md5(cat.path || cat._id || cat.name)，保证每个分类节点的折叠 ID 全局唯一，
 * 且在 CI 全新 npm ci 构建时同样生效。
 */
const fs = require("fs");
const path = require("path");

const TPL = path.join(
  __dirname,
  "../node_modules/hexo-theme-fluid/layout/_partials/category-list.ejs"
);

hexo.on("generateBefore", function () {
  const theme = hexo.theme;
  if (!theme || !fs.existsSync(TPL)) return;

  const src = fs.readFileSync(TPL, "utf8");
  const patched = src.replace(/md5\(cat\.name\)/g, "md5(cat.path || cat._id || cat.name)");
  if (patched !== src) {
    theme.setView("_partials/category-list.ejs", patched);
  }
});
