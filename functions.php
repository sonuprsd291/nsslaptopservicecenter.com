<?php
/**
 * Theme functions and definitions.
 *
 * For additional information on potential customization options,
 * read the developers' documentation:
 *
 * https://developers.elementor.com/docs/hello-elementor-theme/
 *
 * @package HelloElementorChild
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit; // Exit if accessed directly.
}

define( 'HELLO_ELEMENTOR_CHILD_VERSION', '2.0.2' );

/**
 * Load child theme scripts & styles.
 *
 * @return void
 */
function hello_elementor_child_scripts_styles() {

	wp_enqueue_style(
		'hello-elementor-child-style',
		get_stylesheet_directory_uri() . '/style.css',
		[
			'hello-elementor-theme-style',
		],
		HELLO_ELEMENTOR_CHILD_VERSION
	);

}
add_action( 'wp_enqueue_scripts', 'hello_elementor_child_scripts_styles', 20 );


add_action('wp_head', function () {

    if ( ! have_rows('faq_repeater') ) {
        return;
    }

    $faq_schema = [
        "@context" => "https://schema.org",
        "@type" => "FAQPage",
        "mainEntity" => []
    ];

    while ( have_rows('faq_repeater') ) {
        the_row();

        $question = get_sub_field('faq_question');
        $answer   = get_sub_field('faq_answer');

        if ( $question && $answer ) {
            $faq_schema['mainEntity'][] = [
                "@type" => "Question",
                "name" => wp_strip_all_tags($question),
                "acceptedAnswer" => [
                    "@type" => "Answer",
                    "text" => wp_strip_all_tags($answer)
                ]
            ];
        }
    }

    if ( ! empty($faq_schema['mainEntity']) ) {
        echo '<script type="application/ld+json">';
        echo wp_json_encode($faq_schema, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
        echo '</script>';
    }

});




add_action('gform_after_submission', 'gf_push_lead_to_datalayer', 10, 2);

function gf_push_lead_to_datalayer($entry, $form) {

    $email = '';
    $phone = '';
    $first_name = '';
    $last_name = '';
    $zip = '';

    foreach ($form['fields'] as $field) {

        $value = trim(rgar($entry, $field->id));

        // Email
        if ($field->type === 'email') {
            $email = strtolower($value);
        }

        // Phone
        if ($field->type === 'phone') {

            $phone = preg_replace('/\D/', '', $value);

            // Convert Indian 10-digit numbers to 91XXXXXXXXXX
            if (strlen($phone) === 10) {
                $phone = '91' . $phone;
            }

            // Convert +91XXXXXXXXXX to 91XXXXXXXXXX
            if (strlen($phone) === 12 && substr($phone, 0, 2) === '91') {
                $phone = $phone;
            }
        }

        // Name Field
        if (
            $field->type === 'name' ||
            strtolower(trim($field->label)) === 'name'
        ) {

            $parts = preg_split('/\s+/', $value);

            $first_name = array_shift($parts);
            $last_name  = implode(' ', $parts);
        }

        // Pincode Field
        if (
            stripos($field->label, 'pincode') !== false ||
            stripos($field->label, 'pin code') !== false
        ) {
            $zip = preg_replace('/\D/', '', $value);
        }
    }

    ?>
    <script>
    window.dataLayer = window.dataLayer || [];

    dataLayer.push({
        event: 'gravity_lead',

        form_id: '<?php echo esc_js($form['id']); ?>',
        form_name: '<?php echo esc_js($form['title']); ?>',

        email: '<?php echo esc_js($email); ?>',
        phone: '<?php echo esc_js($phone); ?>',

        first_name: '<?php echo esc_js($first_name); ?>',
        last_name: '<?php echo esc_js($last_name); ?>',

        zip: '<?php echo esc_js($zip); ?>',
        country: 'IN'
    });
    </script>
    <?php
}