import scrapy


class ShiciItem(scrapy.Item):
    # 字段名要与后面 item 中的键一致；content 留给第三阶段，url 沿用教材声明但不填值。
    name = scrapy.Field()
    author = scrapy.Field()
    content = scrapy.Field()
    url = scrapy.Field()
