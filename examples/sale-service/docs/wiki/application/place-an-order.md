---
kind: use-case
module: sales
status: current
---

# Place an order

1. The shopper selects [products](../domain/product.md) and quantities through
   [OrderController](../adapters/order-controller.md).
2. The system reads the stock through [ProductCatalog](../adapters/product-catalog.md).
3. The system makes an [order](../domain/order.md) and saves it through
   [OrderRepository](../adapters/order-repository.md).
