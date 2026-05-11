import yaml
import sys
file = sys.argv[1]
dict = yaml.load(open(file))
for keys,values in dict.items():
    print keys, ':', ' ', values
#
#
f = open('tbl_parameters_values.tex','w')
f.write('\n\\begin{table*}[htb]')
f.write('\n\t\\begin{center}')
f.write('\n\t\t \\begin{tabular}{lll}')
f.write('\n\t\t\t\\toprule')
f.write('\n\t\t\t \\multicolumn{3}{c}{')
f.write('\n\t\t\t\t \\textbf{')
f.write('\n\t\t\t\t\t Parameters (time in  weeks) for')
f.write('\n\t\t\t\t\t \\cref{fig:fitting,fig:population_grid}')
f.write('\n\t\t\t\t\t }')
f.write('\n\t\t\t\t }')
f.write('\n\t\t\t\t \\\\')
f.write('\n\t\t\t \\midrule')
#
buffer = '\n\t\t\t $\\Lambda_M = \\num{'
buffer += str(dict['Lambda_M'])+'}$, &'
f.write(buffer)
#
buffer = '\n\t\t\t $\\Lambda_S = \\num{' 
buffer += str(dict['Lambda_S'])+'}$, &'
f.write(buffer)
#
buffer = "\n\t\t\t $\\Lambda_{S_{-1}} = \\num{"
buffer += str(dict['Lambda_S_m1']) +'}$,'
f.write(buffer)
#
#
buffer = '\n\t\t\t \\\\'
f.write(buffer)
#
#
buffer = '\n\t\t\t $\\alpha_c = \\num{'
buffer += str(dict['alpha_c']) +'}$, &'
f.write(buffer)
#
buffer = '\n\t\t\t $\\alpha_h = \\num{'
buffer += str(dict['alpha_h']) +'}$, &'
f.write(buffer)
#
buffer = '\n\t\t\t $b = \\num{'
buffer += str(dict['b']) +'}$,'
f.write(buffer)
#
#
buffer = '\n\t\t\t \\\\'
f.write(buffer)
#
#
buffer = '\n\t\t\t $\\beta_H = \\num{'
buffer += str(dict['beta_H']) +'}$, &'
f.write(buffer)
#
f.write(buffer)
buffer = '\n\t\t\t $\\beta_M = \\num{'
buffer += str(dict['beta_M']) +'}$,'
f.write(buffer)
#
#
buffer = '\n\t\t\t \\\\'
#
#
f.write(buffer)
buffer = '\n\t\t\t $\\mu_H = \\num{'
buffer += str(dict['mu_H']) +'}$, &'
#
f.write(buffer)
buffer = '\n\t\t\t $\\mu_M = \\num{'
buffer += str(dict['mu_M']) +'}$, &'
f.write(buffer)
#
#
buffer = '\n\t\t\t \\\\'
f.write(buffer)
#
#
buffer = '\n\t\t\t $\\sigma = \\num{'
buffer += str(dict['sigma']) +'}$,'
f.write(buffer)
#
#
buffer = '\n\t\t\t \\\\'
f.write(buffer)
#
#
buffer = '\n\t\t\t $\\theta = \\num{'
buffer += str(dict['theta']) +'}$, &'
f.write(buffer)
#
#
buffer = '\n\t\t\t \\\\'
f.write(buffer)
#
#
buffer = '\n\t\t\t $p = \\num{'
buffer += str(dict['p']) +'}$, &'
f.write(buffer)
#
buffer = '\n\t\t\t $h = \\num{'
buffer += str(dict['h']) +'}$, &'
f.write(buffer)
#
buffer = '\n\t\t\t $T = \\num{'
buffer += str(dict['T']) +'}$, &'
#
#
buffer = '\n\t\t\t \\\\'
f.write(buffer)
buffer = '\n\t\t\t \\\\'
f.write(buffer)
#
#
buffer = '\n\t\t\t $S(0) = \\num{'
buffer += str(dict['S_0']) +'}$, &'
f.write(buffer)
#
buffer = '\n\t\t\t $I_{1}(0) = \\num{'
buffer += str(dict['I_10']) +'}$, &'
f.write(buffer)
#
buffer = '\n\t\t\t $I_{2}(0) = \\num{'
buffer += str(dict['I_20']) +'}$,'
f.write(buffer)
#
#
buffer = '\n\t\t\t \\\\'
f.write(buffer)
#
#
buffer = '\n\t\t\t $M_{S}(0) = \\num{'
buffer += str(dict['M_s0']) +'}$, &'
f.write(buffer)
#
buffer = '\n\t\t\t $M_{1}(0) = \\num{'
buffer += str(dict['M_10']) +'}$, &'
f.write(buffer)
#
buffer = '\n\t\t\t $M_{2}(0) = \\num{'
buffer += str(dict['M_20']) +'}$, '
f.write(buffer)
#
#
buffer = '\n\t\t\t \\\\'
f.write(buffer)
#
#
buffer = '\n\t\t\t $S_{-1}(0) = \\num{'
buffer += str(dict['S_m1_0']) +'}$, &'
f.write(buffer)
#
buffer = '\n\t\t\t $Y_{-1}^{[c]} (0) = \\num{'
buffer += str(dict['Y_m1_c0']) +'}$, &'
f.write(buffer)
#
#
buffer = '\n\t\t\t \\\\'
f.write(buffer)
#
#
buffer = '\n\t\t\t $Y_{-1}^{[h]} (0) = \\num{'
buffer += str(dict['Y_m1_h0']) +'}$, &'
f.write(buffer)
#
buffer = '\n\t\t\t $z(0) = \\num{'
buffer += str(dict['z0']) +'}$, &'
f.write(buffer)
#
buffer = '\n\t\t\t $Rec(0) = \\num{'
buffer += str(dict['Rec_0']) +'}$, '
f.write(buffer)
#
#
buffer = '\n\t\t\t \\\\'
f.write(buffer)
#
#
f.write('\n\t\t\t \\bottomrule ')
f.write('\n\t\t \\end{tabular}')
f.write('\n\t \\caption{Parameters of numerical example}')
f.write('\n\t \\end{center}')
f.write('\n\\end{table*}')
f.close()
