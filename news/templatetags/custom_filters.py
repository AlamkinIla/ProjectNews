from django import template

register = template.Library()

BAD_WORDS = ['дурак', 'глупый', 'плохой']

@register.filter()
def censor(value):
    for bad_word in BAD_WORDS:
        value = value.replace(bad_word, '*' * len(bad_word))
    return value