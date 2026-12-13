<?php
// Sonde de santé + identification du pod/conteneur (utile pour tester le load balancing)
header('Content-Type: application/json');
$status = ['status' => 'ok', 'version' => getenv('APP_VERSION') ?: 'dev', 'hostname' => gethostname()];
if (isset($_GET['db'])) {
    try {
        include 'connect.php';
        $db->query('SELECT 1');
        $status['database'] = 'ok';
    } catch (Exception $e) {
        http_response_code(503);
        $status['status'] = 'ko';
        $status['database'] = 'unreachable';
    }
}
echo json_encode($status);
