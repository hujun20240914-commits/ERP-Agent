# 图表参数参考（generate_visualization）

调用方式：`generate_visualization(chart_type="<类型>", chart_config={...})`
`chart_config` 的字段 = 下表中该图表类型的参数。

共 26 种图表。

## area

- 底层工具：`generate_area_chart`
- 适用场景：数据随时间变化趋势，如库存量变化

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Data for area chart, it should be an array of objects, each object contains a `time` field and a `value` field, such as, [{ time: '2015', value: 23 }, { time: '2016', value: 32 }], when stacking is needed for area, the data should contain a `group` field, such as, [{ time: '2015', value: 23, group: 'A' }, { time: '2015… |
| `stack` | boolean | — | False | Whether stacking is enabled. When enabled, area charts require a 'group' field in the data. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |
| `axisXTitle` | string | — |  | Set the x-axis title of chart. |
| `axisYTitle` | string | — |  | Set the y-axis title of chart. |

## bar

- 底层工具：`generate_bar_chart`
- 适用场景：供应商价格横向分类对比

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Data for bar chart, such as, [{ category: '分类一', value: 10 }, { category: '分类二', value: 20 }], when grouping or stacking is needed for bar, the data should contain a `group` field, such as, when [{ category: '北京', value: 825, group: '油车' }, { category: '北京', value: 1000, group: '电车' }]. |
| `group` | boolean | — | False | Whether grouping is enabled. When enabled, bar charts require a 'group' field in the data. When `group` is true, `stack` should be false. |
| `stack` | boolean | — | True | Whether stacking is enabled. When enabled, bar charts require a 'group' field in the data. When `stack` is true, `group` should be false. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |
| `axisXTitle` | string | — |  | Set the x-axis title of chart. |
| `axisYTitle` | string | — |  | Set the y-axis title of chart. |

## boxplot

- 底层工具：`generate_boxplot_chart`
- 适用场景：多类别数据分布对比（箱线图），如供应商交货周期分布

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Data for boxplot chart, such as, [{ category: '分类一', value: 10 }] or [{ category: '分类二', value: 20, group: '组别一' }]. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |
| `axisXTitle` | string | — |  | Set the x-axis title of chart. |
| `axisYTitle` | string | — |  | Set the y-axis title of chart. |

## column

- 底层工具：`generate_column_chart`
- 适用场景：各物料采购量/金额纵向对比

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Data for column chart, such as, [{ category: 'Category A', value: 10 }, { category: 'Category B', value: 20 }], when grouping or stacking is needed for column, the data should contain a 'group' field, such as, [{ category: 'Beijing', value: 825, group: 'Gas Car' }, { category: 'Beijing', value: 1000, group: 'Electric C… |
| `group` | boolean | — | True | Whether grouping is enabled. When enabled, column charts require a 'group' field in the data. When `group` is true, `stack` should be false. |
| `stack` | boolean | — | False | Whether stacking is enabled. When enabled, column charts require a 'group' field in the data. When `stack` is true, `group` should be false. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |
| `axisXTitle` | string | — |  | Set the x-axis title of chart. |
| `axisYTitle` | string | — |  | Set the y-axis title of chart. |

## district_map

- 底层工具：`generate_district_map`
- 适用场景：中国行政区划数据分布，如各省/市采购额分布

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `title` | string | ✅ | — | The map title should not exceed 16 characters. The content should be consistent with the information the map wants to convey and should be accurate, rich, creative, and attractive. |
| `data` | object | ✅ | — | Administrative division data, lower-level administrative divisions are optional. There are usually two scenarios: one is to simply display the regional composition, only `fillColor` needs to be configured, and all administrative divisions are consistent, representing that all blocks are connected as one; the other is t… |
| `width` | number | — | 1600 | Set the width of map, default is 1600. |
| `height` | number | — | 1000 | Set the height of map, default is 1000. |

## dual_axes

- 底层工具：`generate_dual_axes_chart`
- 适用场景：价格+数量双轴复合分析（柱+线）

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `categories` | array<string> | ✅ | — | Categories for dual axes chart, such as, ['2015', '2016', '2017']. |
| `series` | array<object> | ✅ | — | Series for dual axes chart, such as, [{ type: 'column', data: [91.9, 99.1, 101.6, 114.4, 121], axisYTitle: '销售额' }, { type: 'line', data: [0.055, 0.06, 0.062, 0.07, 0.075], 'axisYTitle': '利润率' }]. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |
| `axisXTitle` | string | — |  | Set the x-axis title of chart. |

## fishbone_diagram

- 底层工具：`generate_fishbone_diagram`
- 适用场景：质量问题根因分析（鱼骨图）

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | object | ✅ | — | Data for fishbone diagram chart which is a hierarchical structure, such as, { name: 'main topic', children: [{ name: 'topic 1', children: [{ name: 'subtopic 1-1' }] }] }, and the maximum depth is 3. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |

## flow_diagram

- 底层工具：`generate_flow_diagram`
- 适用场景：采购审批/业务流程步骤展示

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | object | ✅ | — | Data for flow diagram chart, such as, { nodes: [{ name: 'node1' }, { name: 'node2' }], edges: [{ source: 'node1', target: 'node2', name: 'edge1' }] }. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |

## funnel

- 底层工具：`generate_funnel_chart`
- 适用场景：转化漏斗，如采购流程各环节转化率

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Data for funnel chart, such as, [{ category: '浏览网站', value: 50000 }, { category: '放入购物车', value: 35000 }, { category: '生成订单', value: 25000 }, { category: '支付订单', value: 15000 }, { category: '完成交易', value: 8000 }]. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |

## histogram

- 底层工具：`generate_histogram_chart`
- 适用场景：价格/交货周期数值分布频率

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<number> | ✅ | — | Data for histogram chart, it should be an array of numbers, such as, [78, 88, 60, 100, 95]. |
| `binNumber` | number | — | — | Number of intervals to define the number of intervals in a histogram, when not specified, a built-in value will be used. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |
| `axisXTitle` | string | — |  | Set the x-axis title of chart. |
| `axisYTitle` | string | — |  | Set the y-axis title of chart. |

## line

- 底层工具：`generate_line_chart`
- 适用场景：价格/订单量时间趋势

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Data for line chart, it should be an array of objects, each object contains a `time` field and a `value` field, such as, [{ time: '2015', value: 23 }, { time: '2016', value: 32 }], when the data is grouped by time, the `group` field should be used to specify the group, such as, [{ time: '2015', value: 23, group: 'A' },… |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |
| `axisXTitle` | string | — |  | Set the x-axis title of chart. |
| `axisYTitle` | string | — |  | Set the y-axis title of chart. |

## liquid

- 底层工具：`generate_liquid_chart`
- 适用场景：单一百分比指标（水波图），如采购完成率、预算执行率

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `percent` | number | ✅ | — | The percentage value to display in the liquid chart, should be a number between 0 and 1, where 1 represents 100%. For example, 0.75 represents 75%. |
| `shape` | enum[circle|rect|pin|triangle] | — | circle | The shape of the liquid chart, can be 'circle', 'rect', 'pin', or 'triangle'. Default is 'circle'. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |

## mind_map

- 底层工具：`generate_mind_map`
- 适用场景：采购策略/产品架构结构化梳理

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | object | ✅ | — | Data for mind map chart which is a hierarchical structure, such as, { name: 'main topic', children: [{ name: 'topic 1', children: [{ name:'subtopic 1-1' }] }, and the maximum depth is 3. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |

## network_graph

- 底层工具：`generate_network_graph`
- 适用场景：供应商-物料关系网络拓扑

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | object | ✅ | — | Data for network graph chart, such as, { nodes: [{ name: 'node1' }, { name: 'node2' }], edges: [{ source: 'node1', target: 'node2', name: 'edge1' }] } |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |

## organization

- 底层工具：`generate_organization_chart`
- 适用场景：组织架构层级关系

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | object | ✅ | — | Data for organization chart which is a hierarchical structure, such as, { name: 'CEO', description: 'Chief Executive Officer', children: [{ name: 'CTO', description: 'Chief Technology Officer', children: [{ name: 'Dev Manager', description: 'Development Manager' }] }] }, and the maximum depth is 3. |
| `orient` | enum[horizontal|vertical] | — | vertical | Orientation of the organization chart, either horizontal or vertical. Default is vertical, when the level of the chart is more than 3, it is recommended to use horizontal orientation. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |

## path_map

- 底层工具：`generate_path_map`
- 适用场景：路线规划展示，如物流配送路线

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `title` | string | ✅ | — | The map title should not exceed 16 characters. The content should be consistent with the information the map wants to convey and should be accurate, rich, creative, and attractive. |
| `data` | array<object> | ✅ | — | Routes, each group represents all POIs along a route. For example, [{ "data": ["西安钟楼", "西安大唐不夜城", "西安大雁塔"] }, { "data": ["西安曲江池公园", "西安回民街"] }] |
| `width` | number | — | 1600 | Set the width of map, default is 1600. |
| `height` | number | — | 1000 | Set the height of map, default is 1000. |

## pie

- 底层工具：`generate_pie_chart`
- 适用场景：采购金额按分类/供应商占比

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Data for pie chart, it should be an array of objects, each object contains a `category` field and a `value` field, such as, [{ category: '分类一', value: 27 }]. |
| `innerRadius` | number | — | 0 | Set the innerRadius of pie chart, the value between 0 and 1. Set the pie chart as a donut chart. Set the value to 0.6 or number in [0 ,1] to enable it. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |

## pin_map

- 底层工具：`generate_pin_map`
- 适用场景：兴趣点位置分布，如供应商/仓库地理位置

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `title` | string | ✅ | — | The map title should not exceed 16 characters. The content should be consistent with the information the map wants to convey and should be accurate, rich, creative, and attractive. |
| `data` | array<string> | ✅ | — | A list of keywords for the names of points of interest (POIs) in Chinese. These POIs usually contain a group of places with similar locations, so the names should be more descriptive, must adding attributives to indicate that they are different places in the same area, such as "北京市" is better than "北京", "杭州西湖" is bette… |
| `markerPopup` | object | — | — | Marker type, one is simple mode, which is just an icon and does not require `markerPopup` configuration; the other is image mode, which displays location photos and requires `markerPopup` configuration. Among them, `width`/`height`/`borderRadius` can be combined to realize rectangular photos and square photos. In addit… |
| `width` | number | — | 1600 | Set the width of map, default is 1600. |
| `height` | number | — | 1000 | Set the height of map, default is 1000. |

## radar

- 底层工具：`generate_radar_chart`
- 适用场景：供应商多维度综合评分（价格、质量、交期、服务）

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Data for radar chart, it should be an array of objects, each object contains a `name` field and a `value` field, such as, [{ name: 'Design', value: 70 }], when the data is grouped by `group`, the `group` field is required, such as, [{ name: 'Design', value: 70, group: 'Huawei' }]. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |

## sankey

- 底层工具：`generate_sankey_chart`
- 适用场景：数据流向/转化（桑基图），如物料从供应商到仓库流转

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Date for sankey chart, such as, [{ source: 'Landing Page', target: 'Product Page', value: 50000 }, { source: 'Product Page', target: 'Add to Cart', value: 35000 }, { source: 'Add to Cart', target: 'Checkout', value: 25000 }, { source: 'Checkout', target: 'Payment', value: 15000 }, { source: 'Payment', target: 'Purchase… |
| `nodeAlign` | enum[left|right|justify|center] | — | center | Alignment of nodes in the sankey chart, such as, 'left', 'right', 'justify', or 'center'. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |

## scatter

- 底层工具：`generate_scatter_chart`
- 适用场景：价格-质量二维相关性分析

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Data for scatter chart, such as, [{ x: 10, y: 15 }], when the data is grouped, the group name can be specified in the `group` field, such as, [{ x: 10, y: 15, group: 'Group A' }]. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |
| `axisXTitle` | string | — |  | Set the x-axis title of chart. |
| `axisYTitle` | string | — |  | Set the y-axis title of chart. |

## treemap

- 底层工具：`generate_treemap_chart`
- 适用场景：采购金额层级占比（矩形树图）

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Data for treemap chart which is a hierarchical structure, such as, [{ name: 'Design', value: 70, children: [{ name: 'Tech', value: 20 }] }], and the maximum depth is 3. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |

## venn

- 底层工具：`generate_venn_chart`
- 适用场景：集合交集关系（韦恩图），如供应商与物料交叉分析

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Data for venn chart, such as, [{ label: 'A', value: 10, sets: ['A'] }, { label: 'B', value: 20, sets: ['B'] }, { label: 'C', value: 30, sets: ['C'] }, { label: 'AB', value: 5, sets: ['A', 'B'] }]. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |

## violin

- 底层工具：`generate_violin_chart`
- 适用场景：数据分布密度（小提琴图），比箱线图展示更详细分布形态

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Data for violin chart, such as, [{ category: 'Category A', value: 10 }], when the data is grouped, the 'group' field is required, such as, [{ category: 'Category B', value: 20, group: 'Group A' }]. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |
| `axisXTitle` | string | — |  | Set the x-axis title of chart. |
| `axisYTitle` | string | — |  | Set the y-axis title of chart. |

## waterfall

- 底层工具：`generate_waterfall_chart`
- 适用场景：累计增减变化（瀑布图），如采购成本逐项构成

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Data for waterfall chart, it should be an array of objects. Each object must contain a `category` field. For regular items, a `value` field is also required. The `isIntermediateTotal` field marks intermediate subtotals, and the `isTotal` field marks the final total. For example, [{ category: 'Initial', value: 100 }, { … |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |
| `axisXTitle` | string | — |  | Set the x-axis title of chart. |
| `axisYTitle` | string | — |  | Set the y-axis title of chart. |

## word_cloud

- 底层工具：`generate_word_cloud_chart`
- 适用场景：物料名称/供应商高频分析词云

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `data` | array<object> | ✅ | — | Data for word cloud chart, it should be an array of objects, each object contains a `text` field and a `value` field, such as, [{ value: 4.272, text: '形成' }]. |
| `style` | object | — | — | Style configuration for the chart with a JSON object, optional. |
| `theme` | enum[default|academy|dark] | — | default | Set the theme for the chart, optional, default is 'default'. |
| `width` | number | — | 600 | Set the width of chart, default is 600. |
| `height` | number | — | 400 | Set the height of chart, default is 400. |
| `title` | string | — |  | Set the title of chart. |
