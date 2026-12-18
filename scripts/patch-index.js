/**
 * 首页模板注入：将 index.ejs 替换为分类卡片布局。
 *
 * Hexo 在 load 阶段就会预编译主题模板，仅在 generateBefore 改磁盘文件在 CI 全新
 * checkout 单次构建时不生效；因此通过 hexo.theme.setView("index.ejs", ...) 直接替换
 * 内存视图，确保本地与 CI 构建一致生效，且不修改 node_modules。
 */
const CUSTOM = `<%
if (theme.index.slogan.enable) {
  page.subtitle = theme.index.slogan.text || config.subtitle || ''
}
page.banner_img = theme.index.banner_img
page.banner_img_height = theme.index.banner_img_height
page.banner_mask_alpha = theme.index.banner_mask_alpha
%>

<h1 style="display: none"><%= config.title %></h1>

<style>
.category-cards {
  display: flex;
  flex-wrap: wrap;
  gap: 24px;
  justify-content: center;
  padding: 40px 0;
}
.category-card {
  flex: 1 1 280px;
  max-width: 360px;
  border: 1px solid var(--line-color, #eaecef);
  border-radius: 16px;
  padding: 32px 28px;
  background: var(--body-bg-color, #f8f9fa);
  transition: transform 0.2s, box-shadow 0.2s, border-color 0.2s;
  text-decoration: none;
  color: var(--text-color, #3c4858);
}
.category-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
  border-color: var(--link-hover-color, #30a9de);
  color: var(--text-color, #3c4858);
  text-decoration: none;
}
.category-card h2 {
  font-size: 1.5rem;
  margin-bottom: 8px;
  color: var(--post-heading-color, var(--text-color, #1a202c));
}
.category-card p {
  color: var(--sec-text-color, #718096);
  font-size: 0.95rem;
  margin-bottom: 16px;
}
.category-card .card-arrow {
  font-size: 1.05rem;
  font-weight: 500;
  color: var(--post-link-color, #0366d6);
}
.category-card:hover .card-arrow {
  color: var(--link-hover-color, #30a9de);
}
</style>

<div class="category-cards">
  <a class="category-card" href="<%= url_for('/co/') %>">
    <h2>BUAA CO</h2>
    <p>计算机组成原理理论笔记，涵盖组合逻辑、时序逻辑、主存储器、汇编、Cache 与虚存、总线与 IO。</p>
    <span class="card-arrow">查看笔记 →</span>
  </a>
  <a class="category-card" href="<%= url_for('/os/') %>">
    <h2>BUAA OS</h2>
    <p>操作系统实验报告与理论笔记，含 Lab0~Lab6 实验、内存/进程/IO/磁盘/文件系统五大主题。</p>
    <span class="card-arrow">查看笔记 →</span>
  </a>
  <a class="category-card" href="<%= url_for('/ml/') %>">
    <h2>BUAA ML</h2>
    <p>机器学习导论期末复习：按题型汇总的例题与参考解答，含模型评估、贝叶斯决策、感知机、PCA、SVM、K-Means、集成学习、决策树与 BP。</p>
    <span class="card-arrow">查看资料 →</span>
  </a>
  <a class="category-card" href="<%= url_for('/db/') %>">
    <h2>BUAA DB</h2>
    <p>数据库系统原理理论笔记、考前总复习与 2026 期末回忆，配套作业解答与往年题 PDF 仓库。</p>
    <span class="card-arrow">查看笔记 →</span>
  </a>
  <a class="category-card" href="<%= url_for('/notes/') %>">
    <h2>随笔</h2>
    <p>技术之外的日常思考与记录。</p>
    <span class="card-arrow">查看随笔 →</span>
  </a>
</div>
`;

hexo.on("generateBefore", function () {
  if (hexo.theme) {
    hexo.theme.setView("index.ejs", CUSTOM);
  }
});
