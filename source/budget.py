"""Offline scenarios only. No cloud requests or matches."""
import argparse

def estimate(n,seconds,slots=15,vm=.675936,disk=50,setup=5,margin=.10):
    games=100*n*(n-1)
    hours=games*(seconds+setup)*(1+margin)/(3600*slots)
    return games,hours,hours*(vm+disk*.000136986)

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--seconds',nargs='+',type=float,default=[120,240,360])
    cli.add_argument('--engines',nargs='+',type=int,default=[11,15])
    cli.add_argument('--slots',type=int,default=15)
    cli.add_argument('--vm',type=float,default=.675936)
    a=cli.parse_args()
    for n in a.engines:
        for seconds in a.seconds:
            games,hours,cost=estimate(n,seconds,a.slots,a.vm)
            print(f'{n} engines / {games} games / {seconds}s: {hours:.2f} h / {hours/24:.2f} days / USD {cost:.2f}')
