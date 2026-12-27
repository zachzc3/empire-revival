"""Run after build_shapes.py with the same atlas directory argument."""
import json
import build_shapes as b

extra = {'points': [list(b.spot[(name, pop)].coords[0]) for name, pop, _ in b.cities], 'rome': []}
for year, description in [
    (117, 'Trajan’s eastern campaigns brought Rome to its greatest territorial extent.'),
    (284, 'Diocletian became emperor after decades of civil war.'),
    (395, 'Two courts governed the empire after Theodosius died. Both halves are shown.'),
    (476, 'The western imperial court fell. The eastern empire continued from Constantinople.'),
    (565, 'By the end of Justinian’s reign, eastern armies had retaken Italy and parts of North Africa.')]:
    names = ['Roman Empire'] if year < 395 else ['Eastern Roman Empire']
    if year == 395:
        names.append('Western Roman Empire')
    title = 'Roman Empire' if year <= 395 else names[0]
    shape = b.finish(b.C(year, *names), year)
    key = f'rome{year}'
    b.write(key, {0: shape})
    extra['rome'].append(dict(id=key, year=year, title=title, when=f'AD {year}', desc=description,
                              coverage=dict(name=title, **b.tally(shape))))
    print(year, b.km2(shape), flush=True)
with open(b.os.path.join(b.DATA, 'extras.json'), 'w') as out:
    json.dump(extra, out, separators=(',', ':'))
