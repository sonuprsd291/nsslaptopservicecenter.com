<?php
/**
 * Plugin Name: NSS schema without ratings
 * Description: Removes aggregateRating, review and award from Product schema on service-cost and replacement-cost pages. Delete this file to undo.
 */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

function nss_strip_schema_ratings( $html ) {
	$out = preg_replace_callback(
		'#(<script\b[^>]*application/ld\+json[^>]*>)(.*?)(</script>)#is',
		function ( $m ) {
			if ( ! preg_match( '/"(aggregateRating|review|award)"\s*:/', $m[2] ) ) {
				return $m[0];
			}
			$data = json_decode( trim( $m[2] ) );
			if ( ! is_object( $data ) ) {
				return $m[0];
			}
			$nodes   = ( isset( $data->{'@graph'} ) && is_array( $data->{'@graph'} ) ) ? $data->{'@graph'} : array( $data );
			$changed = false;
			foreach ( $nodes as $node ) {
				if ( ! is_object( $node ) || ! isset( $node->{'@type'} ) || ! in_array( 'Product', (array) $node->{'@type'}, true ) ) {
					continue;
				}
				foreach ( array( 'aggregateRating', 'review', 'award' ) as $key ) {
					if ( property_exists( $node, $key ) ) {
						unset( $node->$key );
						$changed = true;
					}
				}
			}
			$json = $changed ? json_encode( $data, JSON_UNESCAPED_UNICODE ) : false;
			return $json ? $m[1] . $json . $m[3] : $m[0];
		},
		$html
	);
	return null === $out ? $html : $out;
}

add_action(
	'template_redirect',
	function () {
		if ( is_singular( array( 'repair-service', 'service-cost' ) ) ) {
			ob_start( 'nss_strip_schema_ratings' );
		}
	},
	0
);
