import pandas as pd 
import numpy as np 
import matplotlib.pyplot as plt
 
try:
    print('Obtendo os dados...')
    ENDERECO_DADOS = 'https://www.ispdados.rj.gov.br/Arquivos/BaseDPEvolucaoMensalCisp.csv'
 
    df_ocorrencias = pd.read_csv(ENDERECO_DADOS, sep=';', encoding='iso-8859-1')
    df_roubo_veiculo = df_ocorrencias[['munic', 'roubo_veiculo']]
    df_roubo_veiculo = df_roubo_veiculo.groupby('munic', as_index=False)['roubo_veiculo'].sum()
    df_roubo_veiculo = df_roubo_veiculo.sort_values(by='roubo_veiculo', ascending=False)
    print(df_roubo_veiculo)
 
except Exception as e:
    print(f'Erro ao obter dados {e}')   
 
try:
    print('Calculando as medidas...')
    array_roubo_veiculo = np.array(df_roubo_veiculo['roubo_veiculo'])
    media_roubo_veiculo = np.mean(array_roubo_veiculo)
    mediana_roubo_veiculo = np.median(array_roubo_veiculo)
    distancia = abs((media_roubo_veiculo - mediana_roubo_veiculo) / mediana_roubo_veiculo * 100)
 
    print('\nMedidas de Tendência Central')
    print(30*"=")
    print(f'Média: {media_roubo_veiculo}')
    print(f'Mediana: {mediana_roubo_veiculo}')
    print(f'Distancia: {distancia} %')
 
    # a média está muito distante da mediana (no caso, ~3.033%).
    # Isso é o primeiro sinal de que NÃO existe um padrão homogêneo entre os municípios: poucos deles concentram um volume muito alto de casos e "puxam" a média pra cima. Nesse cenário a mediana representa muito melhor o município "típico" do que a média.
 
except Exception as e:
    print(f'Erro ao processar as medidas {e}')   
 
try:
    print('Processando os quartis')
    q1 = np.quantile(array_roubo_veiculo, .25)
    q3 = np.quantile(array_roubo_veiculo, .75)
 
    print('\nQuartis')
    print(30*"=")
    print(f'Q1: {q1}')
    print(f'Mediana: {mediana_roubo_veiculo}')
    print(f'Q3: {q3}')
 
    # o intervalo entre Q1 e Q3 (IQR) mostra como está distribuída
    # a metade "central" dos municípios, sem olhar pros extremos ainda.
 
    df_roubo_veiculo_menores = df_roubo_veiculo[df_roubo_veiculo['roubo_veiculo'] < q1]
    df_roubo_veiculo_maiores = df_roubo_veiculo[df_roubo_veiculo['roubo_veiculo'] > q3]
 
    print('\nMunicípios com menos casos de roubos: ')
    print(30*"=")
    print(df_roubo_veiculo_menores.sort_values(by='roubo_veiculo', ascending=True))
 
    # municípios pequenos do interior concentram os menores valores.
 
    print('\nMunicípios com Mais Roubos: ')
    print(30*"=")
    print(df_roubo_veiculo_maiores)
 
    # municípios da Região Metropolitana concentram os maiores valores.
 
except Exception as e:
    print(f'Erro ao obter a distribuição {e}')
 
try: 
    maximo = np.max(array_roubo_veiculo)
    minimo = np.min(array_roubo_veiculo)
    amplitude = maximo - minimo
 
    print('\nMedidas de Dispersão')
    print(30*"=")
    print(f'Máximo: {maximo}')
    print(f'Mínimo: {minimo}')
    print(f'Amplitude Total: {amplitude}')
 
    # a amplitude isolada é uma medida fraca aqui, porque depende só de 2 pontos (o maior e o menor valor) — mas já avisa que comparar municípios em valor absoluto é enganoso.
 
except Exception as e:
    print(f'Erro ao calcular medidas de dispersão: {e}')
 
try:
    iqr = q3 - q1
    limite_inferior = q1 - (1.5 * iqr)
    limite_superior = q3 + (1.5 * iqr)
 
    print('\nMedidas ')
    print(30*"=")
    print(f'Mínimo: {minimo}')
    print(f'Limite Inferior: {limite_inferior}')
    print(f'Q1: {q1}')
    print(f'Mediana: {mediana_roubo_veiculo}')
    print(f'Q3: {q3}')
    print(f'Limite superior: {limite_superior}')
    print(f'Máximo: {maximo}')     
 
    # se o limite inferior calculado for negativo, na prática não existe limite inferior real (não existe roubo negativo) — então nenhum município pode ser outlier "por baixo" nesse critério.
 
except Exception as e:
    print(f'Erro ao calcular os limites: {e}')
 
try:
    df_roubo_veiculo_outliers_superiores = df_roubo_veiculo[df_roubo_veiculo['roubo_veiculo'] > limite_superior]
    df_roubo_veiculo_outliers_inferiores = df_roubo_veiculo[df_roubo_veiculo['roubo_veiculo'] < limite_inferior]
 
    print('\nMunicípios c/ Outliers Inferiores ')
    print(30*"=")
    if len(df_roubo_veiculo_outliers_inferiores) == 0:
        print('Não existe outliers inferiores')
        print('\nComentário: confirma a expectativa do bloco anterior — nenhum município '
              'recupera "anormalmente pouco" pelo critério estatístico do IQR.')
    else:
        print(df_roubo_veiculo_outliers_inferiores.sort_values(by='roubo_veiculo', ascending=True))
 
    print('\nMunicípios c/ Outliers Superiores ')
    print(30*"=")
    if len(df_roubo_veiculo_outliers_superiores) == 0:
        print('Não existe outliers superiores')
    else:
        print(df_roubo_veiculo_outliers_superiores.sort_values(by='roubo_veiculo', ascending=False))
        # esses são, na prática, os municípios que "fogem do padrão" que o Secretário pediu para identificar.

 
except Exception as e:
    print(f'Erro ao Calcular Outliers {e}')
 
try: 
    assimetria = df_roubo_veiculo['roubo_veiculo'].skew()
    curtose = df_roubo_veiculo['roubo_veiculo'].kurtosis()
 
    print('\nMedidas de Distribuição (Forma)')
    print(30*"=")
    print(f'Assimetria (Skewness): {assimetria}')
    print(f'Curtose: {curtose}')
 
    # Assimetria positiva forte = cauda longa à direita (poucos valores muito altos). Curtose alta = distribuição bem "pontuda" no meio, com cauda pesada nos extremos. Os dois juntos reforçam, numericamente, a conclusão de que não existe padrão único.
    # Assimetria de 8.59 (fortemente positiva) confirma que a distribuição tem uma "cauda longa" à direita — poucos municípios com valores muito altos distorcem a forma geral dos dados.
    # Curtose de 77.89 indica uma distribuição "leptocúrtica" pico concentrado e cauda pesada), reforçando que a maioria dos municípios está concentrada em valores baixos, com poucos extremos puxando a cauda.
 
except Exception as e:
    print(f'Erro ao calcular medidas de distribuição {e}')
 
try:
    print('Calculando a variabilidade dos dados')
    variancia = np.var(array_roubo_veiculo)
    distancia_var_media = variancia / (media_roubo_veiculo ** 2 *100)    
    desvio_padrao = np.std(array_roubo_veiculo)
    coef_variacao = desvio_padrao / media_roubo_veiculo
 
    print('\nMedidas de Variabilidade')
    print(30*"=")
    print(f'Variância: {variancia}')
    print(f'Distância entre Variância e a Média: {distancia_var_media} %')
    print(f'Desvio Padrão: {desvio_padrao}')
    print(f'Coeficiente de Variação: {coef_variacao}')
 
    # O CV é a medida mais direta para responder "existe padrão ou é disperso?", porque relativiza o desvio padrão pela própria média.
    # CV acima de 0.3-0.5 (30%-50%) já costuma ser considerado alta dispersão;
    # CV acima de 1 (100%) indica que o desvio padrão é maior que a própria média — sinal forte de ausência de padrão homogêneo.
    # O Coeficiente de Variação de 5.37 (ou seja, 537%) é extremamente alto. Em geral, CV acima de 30-50% já é considerado alta dispersão. 
    # Isso confirma estatisticamente que NÃO existe um padrão homogêneo de recuperação de veículos entre os municípios do RJ — o desvio padrão é maior do que a própria média.'
 
except Exception as e:
    print(f'Erro ao calucular a variabilidade dos dados: {e}')
 
try: 
    plt.subplots(2, 2, figsize=(18, 10))
    plt.suptitle('Roubos de Veículos por Municípios', fontsize=16, fontweight='bold')
 
    # POSIÇÃO 01 - BOXPLOT
    plt.subplot(2, 2, 1)
    plt.boxplot(array_roubo_veiculo, vert=False, showmeans=True) # showfliers=False 
    plt.title('Boxplot da Distribuição')
 
    # POSIÇÃO 2 - MEDIDAS
    plt.subplot(2, 2, 2)
    plt.text(0.1, 0.9, f'Média: {media_roubo_veiculo}', fontsize=9)
    plt.text(0.1, 0.8, f'Distância: {distancia}', fontsize=9)
    plt.text(0.1, 0.7, f'Limite Inferior: {limite_inferior}', fontsize=9)
    plt.text(0.1, 0.6, f'Mínimo: {minimo}', fontsize=9)      
    plt.text(0.1, 0.5, f'Q1: {q1}', fontsize=9)
    plt.text(0.1, 0.4, f'Mediana: {mediana_roubo_veiculo}', fontsize=9)
    plt.text(0.1, 0.3, f'Q3: {q3}', fontsize=9)
    plt.text(0.1, 0.2, f'Limite Superior: {limite_superior}', fontsize=9)
    plt.text(0.1, 0.1, f'Máximo: {maximo}', fontsize=9)
    plt.text(0.1, 0.0, f'Amplitude Total: {amplitude}', fontsize=9)
 
    plt.axis('off')
    plt.title('Resumo Estatístico')
 
 
    # POSIÇÃO 3 - OUTLIERS
    plt.subplot(2, 2, 3)
    df_roubo_veiculo_outliers_superiores = (
        df_roubo_veiculo_outliers_superiores
        .head(10)
        .sort_values(by='roubo_veiculo', ascending=False)
    )
 
    plt.bar(
        df_roubo_veiculo_outliers_superiores['munic'],
        df_roubo_veiculo_outliers_superiores['roubo_veiculo'] 
    )
 
    deslocamento = max(df_roubo_veiculo_outliers_superiores['roubo_veiculo']) * 0.02
 
    for i, valor in enumerate(df_roubo_veiculo_outliers_superiores['roubo_veiculo']):
        plt.text(
            i,  
            valor + deslocamento,  
            f'{valor:,}',
            ha='center'
        )
 
    plt.xticks(rotation=45, ha='right')  
    plt.title('Outliers Superiores')
 
    # POSIÇÃO 4 - HISTOGRAMA
    plt.subplot(2, 2, 4)
    plt.hist(array_roubo_veiculo, bins=390)
    plt.axvline(media_roubo_veiculo, color='green', linewidth=1, label="Média")
    plt.axvline(mediana_roubo_veiculo, color='orange', linewidth=1, label= 'Mediana')
    plt.legend()
 
    contagens, limites = np.histogram(array_roubo_veiculo, bins=390)
 
    print('\nFaixas do Histograma')
    for i in range(len(contagens)):
 
        if contagens[i] > 0:
            print(
                f'Faixa {i+1} - '
                f'{limites[i]:.0f} até {limites[i+1]:.0f} roubos'
                f'=> {contagens[i]} Municípios'
            )
 
    # No histograma, a distância visual entre as linhas de média
    # (verde) e mediana (laranja) é a representação gráfica do mesmo
    # fenômeno comentado no início: a média está deslocada para a direita
    # por causa dos poucos municípios com valores extremos.
    # No histograma, observe a distância entre a linha verde (média) e a 
    # linha laranja (mediana) — esse "espaçamento" é a representação visual da 
    # assimetria já identificada numericamente. A imensa maioria dos municípios se 
    # concentra nas barras mais à esquerda (valores baixos), enquanto a média é 
    # arrastada para a direita por poucos casos extremos.
 
    plt.tight_layout() 
    plt.show()
 
except Exception as e:
    print(f'Erro ao plotar o gráfico: {e}')
