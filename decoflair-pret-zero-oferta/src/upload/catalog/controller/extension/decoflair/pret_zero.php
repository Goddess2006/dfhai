<?php
// decoflair: pret 0 = Solicita oferta
// Ruta: index.php?route=extension/decoflair/pret_zero
// Intoarce produsele active al caror pret de vanzare este 0, in formatul
// {"ids": {"123": "NC103", ...}}. Lista se calculeaza la fiecare cerere,
// deci un produs care primeste pret iese automat din lista.
class ControllerExtensionDecoflairPretZero extends Controller {
    public function index() {
        $store_id = (int)$this->config->get('config_store_id');

        if ($this->customer->isLogged()) {
            $customer_group_id = (int)$this->customer->getGroupId();
        } else {
            $customer_group_id = (int)$this->config->get('config_customer_group_id');
        }

        // Acelasi pret ca in catalog/model/catalog/product.php getProduct():
        // pretul de baza sau reducerea de cantitate pentru 1 bucata,
        // iar o oferta speciala activa cu pret > 0 scoate produsul din lista.
        $sql = "SELECT p.product_id, p.model FROM `" . DB_PREFIX . "product` p
            LEFT JOIN `" . DB_PREFIX . "product_to_store` p2s ON (p.product_id = p2s.product_id)
            WHERE p.status = '1'
              AND p.date_available <= NOW()
              AND p2s.store_id = '" . $store_id . "'
              AND COALESCE((SELECT pd2.price FROM `" . DB_PREFIX . "product_discount` pd2
                    WHERE pd2.product_id = p.product_id
                      AND pd2.customer_group_id = '" . $customer_group_id . "'
                      AND pd2.quantity = '1'
                      AND ((pd2.date_start = '0000-00-00' OR pd2.date_start < NOW())
                       AND (pd2.date_end = '0000-00-00' OR pd2.date_end > NOW()))
                    ORDER BY pd2.priority ASC, pd2.price ASC LIMIT 1), p.price) <= 0
              AND NOT EXISTS (SELECT 1 FROM `" . DB_PREFIX . "product_special` ps
                    WHERE ps.product_id = p.product_id
                      AND ps.customer_group_id = '" . $customer_group_id . "'
                      AND ps.price > 0
                      AND ((ps.date_start = '0000-00-00' OR ps.date_start < NOW())
                       AND (ps.date_end = '0000-00-00' OR ps.date_end > NOW())))";

        $query = $this->db->query($sql);

        $ids = array();

        foreach ($query->rows as $row) {
            $ids[(string)$row['product_id']] = $row['model'];
        }

        $json = array(
            'ids'     => (object)$ids,
            'contact' => str_replace('&amp;', '&', $this->url->link('information/contact'))
        );

        $this->response->addHeader('Content-Type: application/json');
        $this->response->addHeader('Cache-Control: no-cache, max-age=0');
        $this->response->setOutput(json_encode($json));
    }
}
