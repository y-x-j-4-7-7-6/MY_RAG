def get_chunks():
  try:
    with open('./data.md', encoding='utf-8') as f:
      content = f.read()
      lists = []
      header = ''
      for graph in content.split('\n\n'):
        if graph.startswith('#'):
          header = graph
        else:
          lists.append(header+graph)
          header=''
      return lists
  except Exception as e:
    print(f"an error occurred: {e}")

# lines = get_chunks()
# for line in lines:
#   print(line)
#   print('----------')