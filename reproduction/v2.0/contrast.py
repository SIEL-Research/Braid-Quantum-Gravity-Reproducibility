"""Directly evaluate columns 1 and 3 of (55) for the common input in (T5)."""


def evaluate(inputs):
    cols=inputs['row_to_column']
    assert cols[5]==3 and cols[7]==1
    log={}
    for sector in inputs['sectors']:
        m=sector['mask']
        if m not in [0,5]: continue
        y=[(-1 if i in sector['negative_rows'] else 1)*int(c in (1,3)) for i,c in enumerate(cols)]
        assert sum(a*a for a in y)==2
        assert y[7]==1 and y[5]==(1 if m==0 else -1)
        log[m]=dict(sqrt2_output=y,plus_numerator=(y[5]+y[7])**2,denominator=4)
    assert sum(a*b for a,b in zip(log[0]['sqrt2_output'],log[5]['sqrt2_output']))==0
    assert list(map(abs,log[0]['sqrt2_output']))==list(map(abs,log[5]['sqrt2_output']))
    return log
