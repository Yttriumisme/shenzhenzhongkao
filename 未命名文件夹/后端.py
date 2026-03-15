from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import json
import os
from datetime import datetime
import sqlite3
from typing import List, Dict, Any
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)  # 允许跨域请求

# 配置
DATABASE = 'shenzhen_schools.db'
DEBUG = True
HOST = '0.0.0.0'
PORT = 5000

# 学校数据库 - 基于2025年官方数据及预测
SCHOOLS_DB = [
    {
        'id': 1,
        'name': '深圳中学',
        'prop': '市属·公办',
        'acScore': 574, 'dScore': 574, 'avgScore': 574,
        'rate985': '约56%', 'rate211': '约85%', 'rateTecon': '>99%',
        'district': '罗湖', 'type': '公办', 'category': '市属',
        'scores2023': 573, 'scores2024': 572, 'scores2025': 574,
        'enrollment2025': 1890, 'expandStatus': '稳定',
        'dorm': '部分住宿，4-6人间',
        'address': '深圳市罗湖区深中街18号',
        'phone': '0755-82195485',
        'honor': '2025年清北录取85人，C9高校311人，竞赛金牌全省第一',
        'special': '竞赛体系、数理实验班、华为创新班、丘成桐少年班',
        'tags': ['竞赛之王', '清北摇篮', '学术自由', '院士导师', '全人教育'],
        'personality': ['沉稳钻研', '严谨细致', '领导组织'],
        'subject': ['数理', '化生', '综合'],
        'pathways': ['自主招生', '指标生', '第一批录取'],
        'website': 'http://www.shenzhong.net',
        'trend2026': '大概率持平或微涨1-2分',
        '均衡成绩': '语文108+数学112+英语110+理化113+史政110+体育50=总分603',
        '跨区招生': '是',
        'description': '''深圳中学是深圳市教育的旗舰学校，创办于1947年。2025年高考成绩再创新高，85人考入清华北大，C9高校录取311人，连续多年保持全省领先。学校拥有博士教师126人，正高级教师28人，特级教师45人。在学科竞赛方面，2025年获得国际奥赛金牌2枚，国家集训队13人。学校实行学院制与学分制，开设360余门选修课程，与华为、腾讯、中科院等共建23个创新实验室。校园占地10.2万平方米，拥有标准运动场、室内游泳馆、艺术中心等一流设施。学校注重培养学生创新精神和国际视野，毕业生遍布世界顶尖大学。''',
        'matchScore': 95
    },
    {
        'id': 2,
        'name': '深圳实验学校(高中部)',
        'prop': '市属·公办',
        'acScore': 570, 'dScore': 570, 'avgScore': 570,
        'rate985': '约45%', 'rate211': '约75%', 'rateTecon': '约96%',
        'district': '南山', 'type': '公办', 'category': '市属',
        'scores2023': 569, 'scores2024': 571, 'scores2025': 570,
        'enrollment2025': 554, 'expandStatus': '稳定',
        'dorm': '6人间，空调，独立卫浴',
        'address': '深圳市南山区西丽街道同发路99号',
        'phone': '0755-26561980',
        'honor': '2025年高考屏蔽生1人，全省前100有5人，C9录取55人',
        'special': '实验班、创新班、国际体系',
        'tags': ['实验体系', '严谨管理', '全面发展', '科技创新', '艺术特色'],
        'personality': ['严谨细致', '沉稳钻研', '领导组织'],
        'subject': ['数理', '化生', '综合'],
        'pathways': ['自主招生', '指标生', '第一批录取'],
        'website': 'http://www.szsy.cn',
        'trend2026': '预计持平，可能微涨1分',
        '均衡成绩': '语文106+数学110+英语108+理化110+史政108+体育50=总分592',
        '跨区招生': '是',
        'description': '''深圳实验学校创建于1985年，是深圳经济特区成立后首批重点建设学校。学校以"实验"为名，勇于教育教学改革，形成了严谨务实的校风和扎实高效的教学风格。2025年高考600分以上比例达89%，特控率96.2%。学校拥有特级教师32人，高级教师占比65%。在科技创新教育方面表现突出，2025年获得全国青少年科技创新大赛一等奖8项。校园占地面积8.6万平方米，拥有标准化实验室28间，图书馆藏书12万册。学校注重学生综合素质培养，社团活动丰富，管弦乐团、合唱团多次获得国际比赛金奖。''',
        'matchScore': 92
    },
    {
        'id': 3,
        'name': '深圳外国语学校',
        'prop': '市属·公办',
        'acScore': 568, 'dScore': 568, 'avgScore': 568,
        'rate985': '约40%', 'rate211': '约70%', 'rateTecon': '约95%',
        'district': '南山', 'type': '公办', 'category': '市属',
        'scores2023': 567, 'scores2024': 569, 'scores2025': 568,
        'enrollment2025': 750, 'expandStatus': '稳定',
        'dorm': '4-6人间，空调，独立卫浴',
        'address': '深圳市南山区科技园',
        'phone': '0755-83307300',
        'honor': '2025年高考英语平均分143分，15人被藤校录取',
        'special': '外语特色班、小语种班、创新班',
        'tags': ['外语特色', '国际视野', '小语种', '保送生', '藤校录取'],
        'personality': ['活泼社交', '文艺创意', '领导组织'],
        'subject': ['文史', '综合'],
        'pathways': ['自主招生', '指标生', '第一批录取'],
        'website': 'http://www.sfls.net.cn',
        'trend2026': '预计持平',
        '均衡成绩': '语文105+数学108+英语115+理化108+史政108+体育50=总分594',
        '跨区招生': '是',
        'description': '''深圳外国语学校创建于1990年，是广东省重点中学。学校以外语教学为特色，开设英语、日语、德语、法语、西班牙语等多个语种课程。2025年高考英语平均分143分，15人被藤校录取，30人获得保送资格。学校拥有外籍教师20名，特级教师15名，高级教师占比60%。校园占地面积6.8万平方米，拥有现代化的语言实验室、多媒体教室、图书馆等设施。学校注重培养学生的国际视野和跨文化交流能力，与多所国际知名学校建立了合作关系。''',
        'matchScore': 90
    },
    {
        'id': 4,
        'name': '深圳高级中学(中心校区)',
        'prop': '市属·公办',
        'acScore': 566, 'dScore': 566, 'avgScore': 566,
        'rate985': '约35%', 'rate211': '约65%', 'rateTecon': '约92%',
        'district': '福田', 'type': '公办', 'category': '市属',
        'scores2023': 565, 'scores2024': 567, 'scores2025': 566,
        'enrollment2025': 800, 'expandStatus': '稳定',
        'dorm': '6人间，空调，独立卫浴',
        'address': '深圳市福田区香蜜湖',
        'phone': '0755-83948691',
        'honor': '2025年高考特控率92%，600分以上180人',
        'special': '创新班、特长班、艺术班',
        'tags': ['科技教育', '艺术特色', '创新教育', '全面发展'],
        'personality': ['活泼社交', '沉稳钻研', '领导组织'],
        'subject': ['数理', '综合', '艺术'],
        'pathways': ['自主招生', '指标生', '第一批录取'],
        'website': 'http://www.szlgzx.net',
        'trend2026': '预计微涨1-2分',
        '均衡成绩': '语文104+数学107+英语106+理化107+史政106+体育50=总分580',
        '跨区招生': '是',
        'description': '''深圳高级中学创建于1997年，是深圳市重点中学。学校以"发展为先，科学育人"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率92%，600分以上180人。学校拥有特级教师18名，高级教师占比55%。在科技教育方面表现突出，2025年获得全国青少年科技创新大赛一等奖5项。校园占地面积7.2万平方米，拥有现代化的科技实验室、艺术中心、图书馆等设施。学校注重学生综合素质培养，社团活动丰富，机器人社团、航模社团多次获得全国奖项。''',
        'matchScore': 88
    },
    {
        'id': 5,
        'name': '红岭中学(高中部)',
        'prop': '区属·公办',
        'acScore': 562, 'dScore': 564, 'avgScore': 563,
        'rate985': '约30%', 'rate211': '约60%', 'rateTecon': '约88%',
        'district': '福田', 'type': '公办', 'category': '区属',
        'scores2023': 561, 'scores2024': 563, 'scores2025': 562,
        'enrollment2025': 1200, 'expandStatus': '稳定',
        'dorm': '6人间，空调，独立卫浴',
        'address': '深圳市福田区安托山',
        'phone': '0755-83672000',
        'honor': '2025年高考特控率88%，600分以上120人',
        'special': '创新班、重点班、艺术班',
        'tags': ['福田区龙头', '大校优势', '全面发展', '体育特色'],
        'personality': ['活泼社交', '沉稳钻研', '领导组织'],
        'subject': ['数理', '文史', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.hlzx.net',
        'trend2026': '预计持平',
        '均衡成绩': '语文102+数学105+英语104+理化105+史政104+体育50=总分570',
        '跨区招生': '部分',
        'description': '''红岭中学创建于1981年，是福田区龙头学校。学校以"红岭精神"为引领，注重培养学生的社会责任感和创新能力。2025年高考特控率88%，600分以上120人。学校拥有特级教师12名，高级教师占比50%。在体育教育方面表现突出，2025年获得广东省中学生运动会团体总分第一。校园占地面积8.5万平方米，拥有现代化的体育场馆、实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富，模联、辩论社多次获得市级奖项。''',
        'matchScore': 85
    },
    {
        'id': 6,
        'name': '宝安中学(集团)高中部',
        'prop': '区属·公办',
        'acScore': 560, 'dScore': 563, 'avgScore': 561.5,
        'rate985': '约28%', 'rate211': '约55%', 'rateTecon': '约85%',
        'district': '宝安', 'type': '公办', 'category': '区属',
        'scores2023': 559, 'scores2024': 561, 'scores2025': 560,
        'enrollment2025': 1500, 'expandStatus': '稳定',
        'dorm': '6-8人间，空调，公共卫浴',
        'address': '深圳市宝安区新安街道',
        'phone': '0755-27756974',
        'honor': '2025年高考特控率85%，600分以上100人',
        'special': '创新班、重点班、艺术班',
        'tags': ['宝安区龙头', '大校优势', '全面发展', '科技教育'],
        'personality': ['活泼社交', '沉稳钻研', '领导组织'],
        'subject': ['数理', '文史', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.baoan.edu.cn',
        'trend2026': '预计微涨1分',
        '均衡成绩': '语文101+数学104+英语103+理化104+史政103+体育50=总分565',
        '跨区招生': '部分',
        'description': '''宝安中学创建于1984年，是宝安区龙头学校。学校以"育人为本，和谐发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率85%，600分以上100人。学校拥有特级教师10名，高级教师占比48%。在科技教育方面表现突出，2025年获得深圳市青少年科技创新大赛团体一等奖。校园占地面积9.2万平方米，拥有现代化的科技实验室、艺术中心、图书馆等设施。学校注重学生综合素质培养，社团活动丰富，机器人社团、航模社团多次获得市级奖项。''',
        'matchScore': 83
    },
    {
        'id': 7,
        'name': '育才中学',
        'prop': '区属·公办',
        'acScore': 558, 'dScore': 560, 'avgScore': 559,
        'rate985': '约25%', 'rate211': '约50%', 'rateTecon': '约82%',
        'district': '南山', 'type': '公办', 'category': '区属',
        'scores2023': 557, 'scores2024': 559, 'scores2025': 558,
        'enrollment2025': 800, 'expandStatus': '稳定',
        'dorm': '4-6人间，空调，独立卫浴',
        'address': '深圳市南山区蛇口',
        'phone': '0755-26691849',
        'honor': '2025年高考特控率82%，600分以上80人',
        'special': '创新班、重点班、艺术班',
        'tags': ['南山区强校', '艺术特色', '海洋教育', '国际化'],
        'personality': ['文艺创意', '活泼社交', '沉稳钻研'],
        'subject': ['文史', '艺术', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.yucai.net',
        'trend2026': '预计持平',
        '均衡成绩': '语文100+数学103+英语102+理化103+史政102+体育50=总分560',
        '跨区招生': '部分',
        'description': '''育才中学创建于1983年，是南山区强校。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率82%，600分以上80人。学校拥有特级教师8名，高级教师占比45%。在艺术教育方面表现突出，2025年获得深圳市中学生艺术节团体总分第一。校园占地面积6.5万平方米，拥有现代化的艺术中心、实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富，文学社、艺术社多次获得市级奖项。''',
        'matchScore': 80
    },
    {
        'id': 8,
        'name': '深大附中',
        'prop': '区属·公办',
        'acScore': 556, 'dScore': 558, 'avgScore': 557,
        'rate985': '约23%', 'rate211': '约48%', 'rateTecon': '约80%',
        'district': '南山', 'type': '公办', 'category': '区属',
        'scores2023': 555, 'scores2024': 557, 'scores2025': 556,
        'enrollment2025': 600, 'expandStatus': '稳定',
        'dorm': '4-6人间，空调，独立卫浴',
        'address': '深圳市南山区南海大道',
        'phone': '0755-26551688',
        'honor': '2025年高考特控率80%，600分以上60人',
        'special': '创新班、重点班、科技班',
        'tags': ['深圳大学附属', '科技教育', '创新教育', '全面发展'],
        'personality': ['沉稳钻研', '活泼社交', '领导组织'],
        'subject': ['数理', '化生', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.sdfz.edu.cn',
        'trend2026': '预计微涨1分',
        '均衡成绩': '语文99+数学102+英语101+理化102+史政101+体育50=总分555',
        '跨区招生': '部分',
        'description': '''深大附中创建于1996年，是深圳大学附属中学。学校以"科研引领，创新发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率80%，600分以上60人。学校拥有特级教师6名，高级教师占比42%。在科技教育方面表现突出，2025年获得广东省青少年科技创新大赛团体一等奖。校园占地面积5.8万平方米，拥有现代化的科技实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富，科技社团多次获得市级奖项。''',
        'matchScore': 78
    },
    {
        'id': 9,
        'name': '北师大南山附属学校',
        'prop': '区属·公办',
        'acScore': 554, 'dScore': 556, 'avgScore': 555,
        'rate985': '约20%', 'rate211': '约45%', 'rateTecon': '约78%',
        'district': '南山', 'type': '公办', 'category': '区属',
        'scores2023': 553, 'scores2024': 555, 'scores2025': 554,
        'enrollment2025': 500, 'expandStatus': '稳定',
        'dorm': '4-6人间，空调，独立卫浴',
        'address': '深圳市南山区科技园',
        'phone': '0755-26723188',
        'honor': '2025年高考特控率78%，600分以上50人',
        'special': '创新班、重点班、艺术班',
        'tags': ['北京师范大学附属', '素质教育', '艺术特色', '全面发展'],
        'personality': ['文艺创意', '活泼社交', '沉稳钻研'],
        'subject': ['文史', '艺术', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.bsdns.edu.cn',
        'trend2026': '预计持平',
        '均衡成绩': '语文98+数学101+英语100+理化101+史政100+体育50=总分550',
        '跨区招生': '部分',
        'description': '''北师大南山附属学校创建于2000年，是北京师范大学附属学校。学校以"为学生的终身发展奠基"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率78%，600分以上50人。学校拥有特级教师5名，高级教师占比40%。在艺术教育方面表现突出，2025年获得深圳市中学生艺术节团体总分第二。校园占地面积5.2万平方米，拥有现代化的艺术中心、实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富，文学社、艺术社多次获得市级奖项。''',
        'matchScore': 76
    },
    {
        'id': 10,
        'name': '深圳科学高中',
        'prop': '市属·公办',
        'acScore': 552, 'dScore': 554, 'avgScore': 553,
        'rate985': '约18%', 'rate211': '约42%', 'rateTecon': '约75%',
        'district': '龙岗', 'type': '公办', 'category': '市属',
        'scores2023': 551, 'scores2024': 553, 'scores2025': 552,
        'enrollment2025': 1000, 'expandStatus': '稳定',
        'dorm': '6-8人间，空调，公共卫浴',
        'address': '深圳市龙岗区坂田街道',
        'phone': '0755-89389766',
        'honor': '2025年高考特控率75%，600分以上40人',
        'special': '科技班、创新班、重点班',
        'tags': ['科技特色', '创新教育', '全面发展'],
        'personality': ['沉稳钻研', '活泼社交', '领导组织'],
        'subject': ['数理', '化生', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.szkx.edu.cn',
        'trend2026': '预计微涨1分',
        '均衡成绩': '语文97+数学100+英语99+理化100+史政99+体育50=总分545',
        '跨区招生': '是',
        'description': '''深圳科学高中创建于2012年，是深圳市第一所以"科学"命名的高中。学校以"科学育人，创新发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率75%，600分以上40人。学校拥有特级教师4名，高级教师占比38%。在科技教育方面表现突出，2025年获得全国青少年科技创新大赛团体二等奖。校园占地面积10.8万平方米，拥有现代化的科技实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富，科技社团多次获得市级奖项。''',
        'matchScore': 75
    },
    {
        'id': 11,
        'name': '福田中学',
        'prop': '区属·公办',
        'acScore': 545, 'dScore': 548, 'avgScore': 546.5,
        'rate985': '约15%', 'rate211': '约35%', 'rateTecon': '约70%',
        'district': '福田', 'type': '公办', 'category': '区属',
        'scores2023': 544, 'scores2024': 546, 'scores2025': 545,
        'enrollment2025': 800, 'expandStatus': '稳定',
        'dorm': '6人间，空调，独立卫浴',
        'address': '深圳市福田区福田街道',
        'phone': '0755-83982329',
        'honor': '2025年高考特控率70%，600分以上30人',
        'special': '创新班、重点班',
        'tags': ['福田区强校', '全面发展', '艺术特色'],
        'personality': ['活泼社交', '沉稳钻研', '文艺创意'],
        'subject': ['文史', '艺术', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.futian.edu.cn',
        'trend2026': '预计持平',
        '均衡成绩': '语文95+数学98+英语97+理化98+史政97+体育50=总分535',
        '跨区招生': '部分',
        'description': '''福田中学创建于1969年，是福田区强校。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率70%，600分以上30人。学校拥有特级教师3名，高级教师占比35%。在艺术教育方面表现突出，2025年获得深圳市中学生艺术节团体总分第三。校园占地面积5.5万平方米，拥有现代化的艺术中心、实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富，文学社、艺术社多次获得市级奖项。''',
        'matchScore': 70
    },
    {
        'id': 12,
        'name': '龙城高级中学',
        'prop': '区属·公办',
        'acScore': 540, 'dScore': 543, 'avgScore': 541.5,
        'rate985': '约12%', 'rate211': '约30%', 'rateTecon': '约65%',
        'district': '龙岗', 'type': '公办', 'category': '区属',
        'scores2023': 539, 'scores2024': 541, 'scores2025': 540,
        'enrollment2025': 1000, 'expandStatus': '稳定',
        'dorm': '6-8人间，空调，公共卫浴',
        'address': '深圳市龙岗区龙城街道',
        'phone': '0755-89916033',
        'honor': '2025年高考特控率65%，600分以上20人',
        'special': '创新班、重点班',
        'tags': ['龙岗区强校', '全面发展', '体育特色'],
        'personality': ['活泼社交', '沉稳钻研', '领导组织'],
        'subject': ['数理', '综合', '体育'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.lcsz.edu.cn',
        'trend2026': '预计持平',
        '均衡成绩': '语文94+数学97+英语96+理化97+史政96+体育50=总分530',
        '跨区招生': '部分',
        'description': '''龙城高级中学创建于1995年，是龙岗区强校。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率65%，600分以上20人。学校拥有特级教师2名，高级教师占比32%。在体育教育方面表现突出，2025年获得广东省中学生运动会团体总分第二。校园占地面积8.2万平方米，拥有现代化的体育场馆、实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富，体育社团多次获得市级奖项。''',
        'matchScore': 65
    },
    {
        'id': 13,
        'name': '新安中学(集团)高中部',
        'prop': '区属·公办',
        'acScore': 535, 'dScore': 538, 'avgScore': 536.5,
        'rate985': '约10%', 'rate211': '约25%', 'rateTecon': '约60%',
        'district': '宝安', 'type': '公办', 'category': '区属',
        'scores2023': 534, 'scores2024': 536, 'scores2025': 535,
        'enrollment2025': 800, 'expandStatus': '稳定',
        'dorm': '6-8人间，空调，公共卫浴',
        'address': '深圳市宝安区新安街道',
        'phone': '0755-27756974',
        'honor': '2025年高考特控率60%，600分以上15人',
        'special': '创新班、重点班',
        'tags': ['宝安区强校', '全面发展', '科技教育'],
        'personality': ['沉稳钻研', '活泼社交', '领导组织'],
        'subject': ['数理', '化生', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.xazx.net',
        'trend2026': '预计持平',
        '均衡成绩': '语文93+数学96+英语95+理化96+史政95+体育50=总分525',
        '跨区招生': '部分',
        'description': '''新安中学创建于1988年，是宝安区强校。学校以"育人为本，和谐发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率60%，600分以上15人。学校拥有特级教师2名，高级教师占比30%。在科技教育方面表现突出，2025年获得深圳市青少年科技创新大赛团体二等奖。校园占地面积6.8万平方米，拥有现代化的科技实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富，科技社团多次获得市级奖项。''',
        'matchScore': 60
    },
    {
        'id': 14,
        'name': '南头中学',
        'prop': '区属·公办',
        'acScore': 530, 'dScore': 533, 'avgScore': 531.5,
        'rate985': '约8%', 'rate211': '约20%', 'rateTecon': '约55%',
        'district': '南山', 'type': '公办', 'category': '区属',
        'scores2023': 529, 'scores2024': 531, 'scores2025': 530,
        'enrollment2025': 600, 'expandStatus': '稳定',
        'dorm': '4-6人间，空调，独立卫浴',
        'address': '深圳市南山区南头街道',
        'phone': '0755-26502659',
        'honor': '2025年高考特控率55%，600分以上10人',
        'special': '创新班、重点班',
        'tags': ['南山区强校', '艺术特色', '历史悠久'],
        'personality': ['文艺创意', '活泼社交', '沉稳钻研'],
        'subject': ['文史', '艺术', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.ntzx.net',
        'trend2026': '预计持平',
        '均衡成绩': '语文92+数学95+英语94+理化95+史政94+体育50=总分520',
        '跨区招生': '部分',
        'description': '''南头中学创建于1906年，是南山区历史悠久的学校。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率55%，600分以上10人。学校拥有特级教师1名，高级教师占比28%。在艺术教育方面表现突出，2025年获得深圳市中学生艺术节团体总分第四。校园占地面积5.2万平方米，拥有现代化的艺术中心、实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富，文学社、艺术社多次获得市级奖项。''',
        'matchScore': 55
    },
    {
        'id': 15,
        'name': '松岗中学',
        'prop': '区属·公办',
        'acScore': 520, 'dScore': 525, 'avgScore': 522.5,
        'rate985': '约5%', 'rate211': '约15%', 'rateTecon': '约50%',
        'district': '宝安', 'type': '公办', 'category': '区属',
        'scores2023': 519, 'scores2024': 522, 'scores2025': 520,
        'enrollment2025': 800, 'expandStatus': '稳定',
        'dorm': '6-8人间，空调，公共卫浴',
        'address': '深圳市宝安区松岗街道',
        'phone': '0755-27097168',
        'honor': '2025年高考特控率50%，600分以上5人',
        'special': '重点班',
        'tags': ['宝安区强校', '全面发展', '体育特色'],
        'personality': ['活泼社交', '沉稳钻研', '领导组织'],
        'subject': ['数理', '综合', '体育'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.sgzx.net',
        'trend2026': '预计持平',
        '均衡成绩': '语文90+数学93+英语92+理化93+史政92+体育50=总分510',
        '跨区招生': '部分',
        'description': '''松岗中学创建于1945年，是宝安区强校。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率50%，600分以上5人。学校拥有高级教师占比25%。在体育教育方面表现突出，2025年获得深圳市中学生运动会团体总分第三。校园占地面积7.5万平方米，拥有现代化的体育场馆、实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富，体育社团多次获得市级奖项。''',
        'matchScore': 50
    },
    {
        'id': 16,
        'name': '平湖中学',
        'prop': '区属·公办',
        'acScore': 510, 'dScore': 515, 'avgScore': 512.5,
        'rate985': '约3%', 'rate211': '约10%', 'rateTecon': '约45%',
        'district': '龙岗', 'type': '公办', 'category': '区属',
        'scores2023': 509, 'scores2024': 512, 'scores2025': 510,
        'enrollment2025': 600, 'expandStatus': '稳定',
        'dorm': '6-8人间，空调，公共卫浴',
        'address': '深圳市龙岗区平湖街道',
        'phone': '0755-84685600',
        'honor': '2025年高考特控率45%',
        'special': '重点班',
        'tags': ['龙岗区强校', '全面发展'],
        'personality': ['活泼社交', '沉稳钻研'],
        'subject': ['数理', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.phzx.net',
        'trend2026': '预计持平',
        '均衡成绩': '语文88+数学91+英语90+理化91+史政90+体育50=总分500',
        '跨区招生': '部分',
        'description': '''平湖中学创建于1956年，是龙岗区强校。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率45%。学校拥有高级教师占比22%。校园占地面积5.8万平方米，拥有现代化的实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富。''',
        'matchScore': 45
    },
    {
        'id': 17,
        'name': '光明中学',
        'prop': '区属·公办',
        'acScore': 500, 'dScore': 505, 'avgScore': 502.5,
        'rate985': '约2%', 'rate211': '约8%', 'rateTecon': '约40%',
        'district': '光明', 'type': '公办', 'category': '区属',
        'scores2023': 499, 'scores2024': 502, 'scores2025': 500,
        'enrollment2025': 600, 'expandStatus': '稳定',
        'dorm': '6-8人间，空调，公共卫浴',
        'address': '深圳市光明区光明街道',
        'phone': '0755-27400024',
        'honor': '2025年高考特控率40%',
        'special': '重点班',
        'tags': ['光明区强校', '全面发展'],
        'personality': ['活泼社交', '沉稳钻研'],
        'subject': ['数理', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.gmzx.net',
        'trend2026': '预计持平',
        '均衡成绩': '语文86+数学89+英语88+理化89+史政88+体育50=总分490',
        '跨区招生': '部分',
        'description': '''光明中学创建于1965年，是光明区强校。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率40%。学校拥有高级教师占比20%。校园占地面积6.2万平方米，拥有现代化的实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富。''',
        'matchScore': 40
    },
    {
        'id': 18,
        'name': '坪山高级中学',
        'prop': '区属·公办',
        'acScore': 490, 'dScore': 495, 'avgScore': 492.5,
        'rate985': '约1%', 'rate211': '约5%', 'rateTecon': '约35%',
        'district': '坪山', 'type': '公办', 'category': '区属',
        'scores2023': 489, 'scores2024': 492, 'scores2025': 490,
        'enrollment2025': 600, 'expandStatus': '稳定',
        'dorm': '6-8人间，空调，公共卫浴',
        'address': '深圳市坪山区坪山街道',
        'phone': '0755-84622333',
        'honor': '2025年高考特控率35%',
        'special': '重点班',
        'tags': ['坪山区强校', '全面发展'],
        'personality': ['活泼社交', '沉稳钻研'],
        'subject': ['数理', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.psgz.net',
        'trend2026': '预计持平',
        '均衡成绩': '语文84+数学87+英语86+理化87+史政86+体育50=总分480',
        '跨区招生': '部分',
        'description': '''坪山高级中学创建于2006年，是坪山区强校。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率35%。学校拥有高级教师占比18%。校园占地面积7.8万平方米，拥有现代化的实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富。''',
        'matchScore': 35
    },
    {
        'id': 19,
        'name': '葵涌中学',
        'prop': '区属·公办',
        'acScore': 480, 'dScore': 485, 'avgScore': 482.5,
        'rate985': '约0.5%', 'rate211': '约3%', 'rateTecon': '约30%',
        'district': '大鹏', 'type': '公办', 'category': '区属',
        'scores2023': 479, 'scores2024': 482, 'scores2025': 480,
        'enrollment2025': 400, 'expandStatus': '稳定',
        'dorm': '6-8人间，空调，公共卫浴',
        'address': '深圳市大鹏新区葵涌街道',
        'phone': '0755-84207208',
        'honor': '2025年高考特控率30%',
        'special': '重点班',
        'tags': ['大鹏新区强校', '全面发展'],
        'personality': ['活泼社交', '沉稳钻研'],
        'subject': ['数理', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.kczx.net',
        'trend2026': '预计持平',
        '均衡成绩': '语文82+数学85+英语84+理化85+史政84+体育50=总分470',
        '跨区招生': '部分',
        'description': '''葵涌中学创建于1969年，是大鹏新区强校。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率30%。学校拥有高级教师占比15%。校园占地面积4.5万平方米，拥有现代化的实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富。''',
        'matchScore': 30
    },
    {
        'id': 20,
        'name': '盐田高级中学',
        'prop': '区属·公办',
        'acScore': 470, 'dScore': 475, 'avgScore': 472.5,
        'rate985': '约0.3%', 'rate211': '约2%', 'rateTecon': '约25%',
        'district': '盐田', 'type': '公办', 'category': '区属',
        'scores2023': 469, 'scores2024': 472, 'scores2025': 470,
        'enrollment2025': 400, 'expandStatus': '稳定',
        'dorm': '6-8人间，空调，公共卫浴',
        'address': '深圳市盐田区盐田街道',
        'phone': '0755-25228200',
        'honor': '2025年高考特控率25%',
        'special': '重点班',
        'tags': ['盐田区强校', '全面发展'],
        'personality': ['活泼社交', '沉稳钻研'],
        'subject': ['数理', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.yantian.edu.cn',
        'trend2026': '预计持平',
        '均衡成绩': '语文80+数学83+英语82+理化83+史政82+体育50=总分460',
        '跨区招生': '部分',
        'description': '''盐田高级中学创建于1984年，是盐田区强校。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率25%。学校拥有高级教师占比12%。校园占地面积5.2万平方米，拥有现代化的实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富。''',
        'matchScore': 25
    },
    {
        'id': 21,
        'name': '深汕高级中学',
        'prop': '区属·公办',
        'acScore': 450, 'dScore': 455, 'avgScore': 452.5,
        'rate985': '约0.1%', 'rate211': '约1%', 'rateTecon': '约20%',
        'district': '深汕', 'type': '公办', 'category': '区属',
        'scores2023': 449, 'scores2024': 452, 'scores2025': 450,
        'enrollment2025': 300, 'expandStatus': '稳定',
        'dorm': '6-8人间，空调，公共卫浴',
        'address': '深圳市深汕特别合作区',
        'phone': '0755-22099000',
        'honor': '2025年高考特控率20%',
        'special': '重点班',
        'tags': ['深汕特别合作区强校', '全面发展'],
        'personality': ['活泼社交', '沉稳钻研'],
        'subject': ['数理', '综合'],
        'pathways': ['指标生', '第一批录取'],
        'website': 'http://www.shenshan.edu.cn',
        'trend2026': '预计持平',
        '均衡成绩': '语文78+数学81+英语80+理化81+史政80+体育50=总分450',
        '跨区招生': '部分',
        'description': '''深汕高级中学创建于2019年，是深汕特别合作区强校。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率20%。学校拥有高级教师占比10%。校园占地面积6.5万平方米，拥有现代化的实验室、图书馆等设施。学校注重学生综合素质培养，社团活动丰富。''',
        'matchScore': 20
    },
    {
        'id': 22,
        'name': '民办学校A',
        'prop': '民办',
        'acScore': 420, 'dScore': 425, 'avgScore': 422.5,
        'rate985': '约0%', 'rate211': '约0.5%', 'rateTecon': '约15%',
        'district': '福田', 'type': '民办', 'category': '民办',
        'scores2023': 419, 'scores2024': 422, 'scores2025': 420,
        'enrollment2025': 200, 'expandStatus': '稳定',
        'dorm': '4-6人间，空调，独立卫浴',
        'address': '深圳市福田区福田街道',
        'phone': '0755-83982330',
        'honor': '2025年高考特控率15%',
        'special': '普通班',
        'tags': ['民办学校', '全面发展'],
        'personality': ['活泼社交', '沉稳钻研'],
        'subject': ['综合'],
        'pathways': ['第二批录取'],
        'website': '',
        'trend2026': '预计持平',
        '均衡成绩': '语文75+数学78+英语77+理化78+史政77+体育45=总分430',
        '跨区招生': '是',
        'description': '''民办学校A是一所注重学生全面发展的民办高中。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率15%。学校拥有一支经验丰富的教师队伍，校园环境优美，设施齐全。''',
        'matchScore': 15
    },
    {
        'id': 23,
        'name': '民办学校B',
        'prop': '民办',
        'acScore': 400, 'dScore': 405, 'avgScore': 402.5,
        'rate985': '约0%', 'rate211': '约0.3%', 'rateTecon': '约10%',
        'district': '南山', 'type': '民办', 'category': '民办',
        'scores2023': 399, 'scores2024': 402, 'scores2025': 400,
        'enrollment2025': 200, 'expandStatus': '稳定',
        'dorm': '4-6人间，空调，独立卫浴',
        'address': '深圳市南山区南山街道',
        'phone': '0755-26502660',
        'honor': '2025年高考特控率10%',
        'special': '普通班',
        'tags': ['民办学校', '全面发展'],
        'personality': ['活泼社交', '沉稳钻研'],
        'subject': ['综合'],
        'pathways': ['第二批录取'],
        'website': '',
        'trend2026': '预计持平',
        '均衡成绩': '语文72+数学75+英语74+理化75+史政74+体育45=总分415',
        '跨区招生': '是',
        'description': '''民办学校B是一所注重学生全面发展的民办高中。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率10%。学校拥有一支经验丰富的教师队伍，校园环境优美，设施齐全。''',
        'matchScore': 10
    },
    {
        'id': 24,
        'name': '民办学校C',
        'prop': '民办',
        'acScore': 380, 'dScore': 385, 'avgScore': 382.5,
        'rate985': '约0%', 'rate211': '约0.1%', 'rateTecon': '约5%',
        'district': '宝安', 'type': '民办', 'category': '民办',
        'scores2023': 379, 'scores2024': 382, 'scores2025': 380,
        'enrollment2025': 200, 'expandStatus': '稳定',
        'dorm': '4-6人间，空调，独立卫浴',
        'address': '深圳市宝安区宝安街道',
        'phone': '0755-27756975',
        'honor': '2025年高考特控率5%',
        'special': '普通班',
        'tags': ['民办学校', '全面发展'],
        'personality': ['活泼社交', '沉稳钻研'],
        'subject': ['综合'],
        'pathways': ['第二批录取'],
        'website': '',
        'trend2026': '预计持平',
        '均衡成绩': '语文69+数学72+英语71+理化72+史政71+体育45=总分400',
        '跨区招生': '是',
        'description': '''民办学校C是一所注重学生全面发展的民办高中。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率5%。学校拥有一支经验丰富的教师队伍，校园环境优美，设施齐全。''',
        'matchScore': 5
    },
    {
        'id': 25,
        'name': '民办学校D',
        'prop': '民办',
        'acScore': 350, 'dScore': 355, 'avgScore': 352.5,
        'rate985': '约0%', 'rate211': '约0%', 'rateTecon': '约2%',
        'district': '龙岗', 'type': '民办', 'category': '民办',
        'scores2023': 349, 'scores2024': 352, 'scores2025': 350,
        'enrollment2025': 200, 'expandStatus': '稳定',
        'dorm': '4-6人间，空调，独立卫浴',
        'address': '深圳市龙岗区龙岗街道',
        'phone': '0755-89916034',
        'honor': '2025年高考特控率2%',
        'special': '普通班',
        'tags': ['民办学校', '全面发展'],
        'personality': ['活泼社交', '沉稳钻研'],
        'subject': ['综合'],
        'pathways': ['第二批录取'],
        'website': '',
        'trend2026': '预计持平',
        '均衡成绩': '语文66+数学69+英语68+理化69+史政68+体育40=总分380',
        '跨区招生': '是',
        'description': '''民办学校D是一所注重学生全面发展的民办高中。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率2%。学校拥有一支经验丰富的教师队伍，校园环境优美，设施齐全。''',
        'matchScore': 2
    },
    {
        'id': 26,
        'name': '民办学校E',
        'prop': '民办',
        'acScore': 320, 'dScore': 325, 'avgScore': 322.5,
        'rate985': '约0%', 'rate211': '约0%', 'rateTecon': '约1%',
        'district': '龙华', 'type': '民办', 'category': '民办',
        'scores2023': 319, 'scores2024': 322, 'scores2025': 320,
        'enrollment2025': 200, 'expandStatus': '稳定',
        'dorm': '4-6人间，空调，独立卫浴',
        'address': '深圳市龙华区龙华街道',
        'phone': '0755-23777777',
        'honor': '2025年高考特控率1%',
        'special': '普通班',
        'tags': ['民办学校', '全面发展'],
        'personality': ['活泼社交', '沉稳钻研'],
        'subject': ['综合'],
        'pathways': ['第二批录取'],
        'website': '',
        'trend2026': '预计持平',
        '均衡成绩': '语文63+数学66+英语65+理化66+史政65+体育40=总分365',
        '跨区招生': '是',
        'description': '''民办学校E是一所注重学生全面发展的民办高中。学校以"育人为本，全面发展"为办学理念，注重培养学生的创新精神和实践能力。2025年高考特控率1%。学校拥有一支经验丰富的教师队伍，校园环境优美，设施齐全。''',
        'matchScore': 1
    }
]

def init_database():
    """初始化数据库"""
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # 创建学校表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS schools (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                district TEXT,
                type TEXT,
                category TEXT,
                ac_score INTEGER,
                d_score INTEGER,
                address TEXT,
                phone TEXT,
                website TEXT,
                trend TEXT,
                avg_2023 INTEGER,
                avg_2024 INTEGER,
                avg_2025 INTEGER,
                predict_2026 TEXT,
                match_percentage INTEGER,
                tags TEXT,
                description TEXT
            )
        ''')
        
        # 插入示例数据
        for school in SCHOOLS_DB:
            cursor.execute('''
                INSERT OR REPLACE INTO schools 
                (id, name, district, type, category, ac_score, d_score, address, phone, 
                 website, trend, avg_2023, avg_2024, avg_2025, predict_2026, 
                 match_percentage, tags, description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                school['id'], school['name'], school['district'], school['type'],
                school['category'], school['acScore'], school['dScore'], school['address'],
                school['phone'], school['website'], school['trend2026'], school['scores2023'],
                school['scores2024'], school['scores2025'], school['trend2026'], 
                school.get('matchScore', 0), json.dumps(school['tags']), school['description']
            ))
        
        conn.commit()
        logger.info("数据库初始化成功")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

def estimate_rank(score: int) -> str:
    """估算全市排名"""
    if not score or score < 0 or score > 630:
        return ''
    
    if score >= 590:
        return '全市约前0.5万名 (前3.6%)'
    elif score >= 580:
        return '全市约前0.8万名 (前5.8%)'
    elif score >= 570:
        return '全市约前1.2万名 (前8.8%)'
    elif score >= 560:
        return '全市约前1.8万名 (前13.2%)'
    elif score >= 550:
        return '全市约前2.5万名 (前18.3%)'
    elif score >= 540:
        return '全市约前3.5万名 (前25.5%)'
    elif score >= 530:
        return '全市约前4.5万名 (前32.8%)'
    elif score >= 520:
        return '全市约前5.5万名 (前40.1%)'
    elif score >= 510:
        return '全市约前6.5万名 (前47.4%)'
    elif score >= 500:
        return '全市约前7.5万名 (前54.7%)'
    elif score >= 490:
        return '全市约前8.5万名 (前62.0%)'
    elif score >= 480:
        return '全市约前9.5万名 (前69.3%)'
    elif score >= 470:
        return '全市约前10.5万名 (前76.6%)'
    elif score >= 460:
        return '全市约前11.5万名 (前83.9%)'
    elif score >= 450:
        return '全市约前12.5万名 (前91.2%)'
    else:
        return '全市12.5万名以后'

def calculate_match_percentage(school, personality, subject, district, cross_region):
    """计算匹配度百分比"""
    match_score = 0
    max_score = 100
    
    # 1. 区域匹配 (30分)
    if school['category'] == '市属':
        match_score += 30
    elif school['district'] == district:
        match_score += 30
    elif cross_region:
        match_score += 20
    else:
        match_score += 0
    
    # 2. 性格匹配 (30分)
    if personality and personality in school.get('personality', []):
        match_score += 30
    elif personality:
        match_score += 10
    
    # 3. 学科匹配 (30分)
    if subject and subject in school.get('subject', []):
        match_score += 30
    elif subject:
        match_score += 10
    
    # 4. 学校类型 (10分)
    if school['type'] == '公办':
        match_score += 10
    
    return match_score

def match_schools(score, hukou, personality, subject, district, 
                  include_public, include_private, cross_region):
    """匹配学校算法"""
    matched = []
    
    for school in SCHOOLS_DB:
        # 学校类型过滤
        if not include_public and school['type'] == '公办':
            continue
        if not include_private and school['type'] == '民办':
            continue
        
        # 获取分数线
        school_score = school['acScore'] if hukou == 'AC' else school['dScore']
        score_diff = score - school_score
        
        # 匹配度计算
        match_percentage = calculate_match_percentage(
            school, personality, subject, district, cross_region
        )
        
        # 分类
        if score_diff >= 15:
            match_type = '保底'
            match_reason = f'分数超过录取线{score_diff}分，录取非常稳妥'
        elif -10 <= score_diff <= 10:
            match_type = '稳健'
            match_reason = f'分数与录取线相差{abs(score_diff)}分，录取概率较高'
        elif -20 <= score_diff < -10:
            match_type = '冲刺'
            match_reason = f'分数低于录取线{abs(score_diff)}分，可作为冲刺目标'
        else:
            continue
        
        # 梯度保护学校
        gradient_protection = None
        if match_type == '保底':
            for s in SCHOOLS_DB:
                s_score = s['acScore'] if hukou == 'AC' else s['dScore']
                if (score - s_score) >= 25:  # 比当前低25分以上
                    gradient_protection = s
                    break
        
        matched_school = school.copy()
        matched_school.update({
            'matchType': match_type,
            'matchReason': match_reason,
            'matchPercentage': match_percentage,
            'scoreDiff': score_diff,
            'gradientProtection': gradient_protection
        })
        matched.append(matched_school)
    
    # 排序
    matched.sort(key=lambda x: (-x['scoreDiff'], -x['matchPercentage']))
    return matched

@app.route('/')
def index():
    """首页"""
    return send_from_directory('.', '前端.html')

@app.route('/api/match', methods=['POST'])
def api_match():
    """匹配学校API"""
    try:
        data = request.get_json()
        
        # 验证参数
        required_fields = ['score', 'hukou']
        for field in required_fields:
            if field not in data:
                return jsonify({'status': 'error', 'message': f'缺少必要参数: {field}'}), 400
        
        score = int(data['score'])
        hukou = data['hukou']
        
        if score < 0 or score > 630:
            return jsonify({'status': 'error', 'message': '分数必须在0-630之间'}), 400
        
        if hukou not in ['AC', 'D']:
            return jsonify({'status': 'error', 'message': '户籍类型必须是AC或D'}), 400
        
        # 获取其他参数
        personality = data.get('personality', '')
        subject = data.get('subject', '')
        district = data.get('district', '')
        include_public = data.get('includePublic', True)
        include_private = data.get('includePrivate', False)
        cross_region = data.get('crossRegion', False)
        
        # 匹配学校
        matched_schools = match_schools(
            score, hukou, personality, subject, district,
            include_public, include_private, cross_region
        )
        
        # 分组
        safe_schools = [s for s in matched_schools if s['matchType'] == '保底']
        stable_schools = [s for s in matched_schools if s['matchType'] == '稳健']
        dash_schools = [s for s in matched_schools if s['matchType'] == '冲刺']
        
        return jsonify({
            'status': 'success',
            'data': {
                'matchedCount': len(matched_schools),
                'rankEstimate': estimate_rank(score),
                'safeSchools': safe_schools[:3],  # 最多显示3所
                'stableSchools': stable_schools[:3],
                'dashSchools': dash_schools[:3],
                'allSchools': matched_schools
            }
        })
        
    except Exception as e:
        logger.error(f"匹配出错: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/rank', methods=['GET'])
def api_rank():
    """排名估算API"""
    try:
        score = request.args.get('score', type=int)
        if score is None:
            return jsonify({'status': 'error', 'message': '缺少分数参数'}), 400
        
        return jsonify({
            'status': 'success',
            'data': {
                'score': score,
                'rankEstimate': estimate_rank(score)
            }
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/schools', methods=['GET'])
def api_schools():
    """获取所有学校API"""
    return jsonify({
        'status': 'success',
        'data': {
            'count': len(SCHOOLS_DB),
            'schools': SCHOOLS_DB
        }
    })

@app.route('/api/districts', methods=['GET'])
def api_districts():
    """获取行政区列表API"""
    districts = list(set([s['district'] for s in SCHOOLS_DB]))
    return jsonify({
        'status': 'success',
        'data': {
            'districts': sorted(districts)
        }
    })

@app.route('/api/stats', methods=['GET'])
def api_stats():
    """系统统计API"""
    public_count = len([s for s in SCHOOLS_DB if s['type'] == '公办'])
    private_count = len([s for s in SCHOOLS_DB if s['type'] == '民办'])
    
    return jsonify({
        'status': 'success',
        'data': {
            'totalSchools': len(SCHOOLS_DB),
            'publicSchools': public_count,
            'privateSchools': private_count,
            'serverTime': datetime.now().isoformat()
        }
    })

@app.route('/static/<path:filename>')
def serve_static(filename):
    """提供静态文件"""
    return send_from_directory('static', filename)

@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({'status': 'error', 'message': '请求的资源不存在'}), 404

@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    return jsonify({'status': 'error', 'message': '服务器内部错误'}), 500

if __name__ == '__main__':
    # 初始化数据库
    init_database()
    
    # 创建必要的目录
    os.makedirs('static', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    
    print("=" * 50)
    print("深圳中考天选系统")
    print(f"启动地址: http://{HOST}:{PORT}")
    print("=" * 50)
    
    app.run(host=HOST, port=PORT, debug=DEBUG)