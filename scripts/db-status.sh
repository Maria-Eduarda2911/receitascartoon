#!/usr/bin/env bash
# Mostra o papel de cada instância do PostgreSQL e quantas receitas cada uma enxerga.
NS=receitas
kubectl -n $NS get cluster receitas-db
echo
for p in $(kubectl -n $NS get pod -l cnpg.io/cluster=receitas-db,cnpg.io/instanceRole -o name 2>/dev/null); do
  role=$(kubectl -n $NS get "$p" -o jsonpath='{.metadata.labels.cnpg\.io/instanceRole}')
  node=$(kubectl -n $NS get "$p" -o jsonpath='{.spec.nodeName}')
  n=$(kubectl -n $NS exec "$p" -c postgres -- psql -U postgres -d receitas -Atc 'SELECT count(*) FROM receitas' 2>/dev/null || echo "?")
  printf '%-16s %-8s %-10s receitas=%s\n' "${p#pod/}" "$role" "$node" "$n"
done
