import yaml
import sys
file = sys.argv[1]
dict = yaml.load(open(file))
for keys,values in dict.items():
    print keys, ':', ' ', values
