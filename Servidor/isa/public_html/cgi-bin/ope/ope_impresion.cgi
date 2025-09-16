#!C:\perl\bin\perl.exe

use lib qw(/Servidor/isa/modulos);
use warnings;
use strict;

#Please use TABSTOP=4 for best view

 use PDF::API2;
 use PDF::Table;
 use Std::Config;
 use Std::Theme;
 use Std::Query;
 use Seg::Usuario;
 use Seg::Mensaje;
 use Seg::Permisos;
 use Std::Fecha;
 use Std::Numero;
 use Ope::Operacion;
 use Ope::Buque;
 use Ope::Sucursal;
 use Ope::Cliente;
 use Ope::Config;
 use Std::Forms;
 use Date::Simple('date','today','ymd');

use constant mm => 25.4 / 72;


# 
my $conexionbd = Std::BD->conecto(); 
#
my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $forminput	= Std::Forms->new();
#
# MMQT Hasta agregar Permisos
#
#my $id_programa="impresion";
#my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $curr_page_num=1;
my $pdf;
my $logo;
my $encabezado ; 

my $param 			    	= Std::Parametros->new();
my $id_operacion           	= $param->getparam("id");
my $operacion           	= $param->getparam("operacion");
##my $id_banco				= $param->getparam("id_banco");

#
# PROGRAMA PRINCIPAL 
#
my $nro_proforma 	= $forminput->getfield('nro_proforma');
my $id_banco 		= $forminput->getfield('id_banco');
$Std::Config::debugging_digikol->ShowOnDebug(" Id operacion : " . $id_operacion . "<br>");       
$Std::Config::debugging_digikol->ShowOnDebug(" Nro operacion : " . $operacion . "<br>");       
my $obj_operacion = Ope::Operacion->new($conexionbd->conexion(), $id_operacion);
my $archivo = generar_pdf($obj_operacion, $id_banco, $nro_proforma);
#my $archivo = "";
&presento_pantalla($archivo);
1;


## ($end_page, $pages_spanned, $table_bot_y) = $pdftable->table(
##     $pdf,               # A PDF::API2 instance
##     $page_to_start_on,  # A PDF::API2::Page instance created with $page_to_start_on = $pdf->page(); 
##     $data,              # 2D arrayref of text strings
##     x  => $left_edge_of_table,    #X - coordinate of upper left corner
##     w  => 570, # width of table.
##     start_y => $initial_y_position_on_first_page,
##     next_y  => $initial_y_position_on_every_new_page,
##     start_h => $table_height_on_first_page,
##     next_h  => $table_height_on_every_new_page,
##     #OPTIONAL PARAMS BELOW
##     max_word_length=> 20,   # add a space after every 20th symbol in long words like serial numbers
##     padding        => 5,    # cell padding
##     padding_top    => 10,   # top cell padding, overides padding
##     padding_right  => 10,   # right cell padding, overides padding
##     padding_left   => 10,   # left cell padding, overides padding
##     padding_bottom => 10,   # bottom padding, overides -padding
##     border         => 1,    # border width, default 1, use 0 for no border
##     border_color   => 'red',# default black
##     font           => $pdf->corefont("Helvetica", -encoding => "utf8"), # default font
##     font_size      => 12,
##     font_color_odd => 'purple',
##     font_color_even=> 'black',
##     background_color_odd  => 'gray',         #cell background color for odd rows
##     background_color_even => 'lightblue',     #cell background color for even rows
##     new_page_func  => $code_ref,  # see section TABLE SPANNING
##     header_props   => $hdr_props, # see section HEADER ROW PROPERTIES
##     column_props   => $col_props, # see section COLUMN PROPERTIES
##     cell_props     => $row_props, # see section CELL PROPERTIES
## )


sub generar_pdf {
    my $obj_operacion 	= shift;
	my $id_banco		= shift;
	my $nro_proforma	= shift;
    
	$Std::Config::debugging_digikol->ShowOnDebug('BANCO:  ' . $id_banco . ' <br>');   
    my $pdftable = new PDF::Table;
	my $result = "";
 
    my $directorio = $Std::Config::DirImpresiones;
 
    my $archivo    = $directorio . "/proforma_" . $obj_operacion->getProperty('nro_ext_operacion') . ".pdf";
 
   $pdf = new PDF::API2(-file => $archivo);
   my $page = $pdf->page();
   $pdf->mediabox('A4');
   # A4 as defined by PDF::API2 is h=842 w=545 for portrait


	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $obj_operacion->getProperty('id_sucursal'));
	$result = $sucursal_aux->updateNro_proforma($nro_proforma);
	$Std::Config::debugging_digikol->ShowOnDebug('RESULT:  ' . $result . ' <br>');
	if ($result)
	{
		return 1;
	}
	$sucursal_aux->getInfoBanco($id_banco);
	
	if ($obj_operacion->getProperty('id_sucursal')  eq 1){
		$logo = $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logo_con_datos.gif';
	}else{
		$logo = $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs' . "\\" . $sucursal_aux->getProperty('logo');
	}
	
    $Std::Config::debugging_digikol->ShowOnDebug('LOGO:  ' . $logo . ' <br>');                         
	$Std::Config::debugging_digikol->ShowOnDebug('BANCO:  ' . $sucursal_aux->getProperty('banco') . ' <br>');     


   my $curr_page     = $page;
   my $prev_page     = $page;
   my $curr_start_y  = 0;
   my $curr_head_y  = 0;
   my $pages_spanned = 0;

   #
   # Armo Encabezado
   #
  
   my $encabezado2 ; 
   my $encabezado3;
   #getEncabezado($obj_operacion);
#   my $encabezado = ""; 
                       

	$$encabezado[0] = ['Bank Transfer Details:', ''];

    $$encabezado[1] = ['Beneficiary Bank:', ''];
	$$encabezado[2] = [ $sucursal_aux->getProperty('banco'), ''];
	
	$$encabezado[3] = ['Swift: ' . $sucursal_aux->getProperty('swift'), 'PRO-FORMA D/A'];

	$$encabezado[4] = ['Beneficiary:', ''];
	
	my $anio  = substr  today->year, 2, 2; 
	my $v_nro_proforma = 'Nbr.:  ' . $anio . '/' . $nro_proforma;
	$$encabezado[5] = [ $sucursal_aux->getProperty('beneficiario'), $v_nro_proforma];
	$$encabezado[6] = ['Account Nbr: ' .  $sucursal_aux->getProperty('nro_cuenta'), ''];
	if ( $sucursal_aux->getProperty('ABA') )
	{
		$$encabezado[7] = ['ABA: ' .  $sucursal_aux->getProperty('ABA'), ''];
	} else {
		$$encabezado[7] = ['', ''];
	}	


	if ($obj_operacion->getProperty('id_sucursal')  ne 1){
		$$encabezado2[0] = [$sucursal_aux->getProperty('nombre_empresa'), ''];
		$$encabezado2[1] = [$sucursal_aux->getProperty('calle'), ''];
		$$encabezado2[2] = [$sucursal_aux->getProperty('estado_dir') . ', ' . $sucursal_aux->getProperty('id_pais'), 'Date'];
		$$encabezado2[3] = ['Phone: ' . $sucursal_aux->getProperty('phone'), today->format("%d-%b-%y")];
		$$encabezado2[4] = ['E-mail: ' . $sucursal_aux->getProperty('email'), ''];
	}
	#==== Campo Cliente
	my $obj_cliente 	= Ope::Cliente->new($conexionbd->conexion(),
								$obj_operacion->getProperty('id_sucursal'),
								$obj_operacion->getProperty('id_cliente'));
		
	$$encabezado3[0] = ['Company: ' .  $obj_cliente->getProperty('descripcion') ];
    $$encabezado3[1] = ['Address: ' .  $obj_cliente->getProperty('domicilio') . ' ' . 
									   $obj_cliente->getProperty('localidad')];
   ## GENERO LLAMADA A TABLA             
   ($curr_page, $curr_start_y) = printEncabezado($pdftable, $pdf, $curr_page, $encabezado, 
													$encabezado2, $encabezado3, $logo, $obj_operacion->getProperty('id_sucursal'));
	$curr_start_y = $curr_start_y - 10 ;
	my $imprimible = $curr_start_y;
    my $next_page_start_y =  750; #$curr_start_y ;												
   $Std::Config::debugging_digikol->ShowOnDebug('luego del encabezado.....curr_page ' . $curr_page . ' <br>');                         
   $Std::Config::debugging_digikol->ShowOnDebug('luego del encabezado.....curr_start_y ' . $curr_start_y . ' <br>');    

	
   ($result, my $barco_data) = getEncabezado($obj_operacion);
    if ( $result ) 
    {
		return $result;
	}	

	## GENERO LLAMADA A TABLA             
   ($curr_page, $curr_start_y) = addVesselTable ($pdftable,$pdf, $curr_page, $barco_data, 
														$curr_start_y, $next_page_start_y);


    ( my $arregloitemsgen, my $cantitemsgen ) = $obj_operacion->GetAllItemsProforma();
	
  
   $Std::Config::debugging_digikol->ShowOnDebug('luego del encabezado.....curr_page ' . $curr_page . ' <br>');                         
   $Std::Config::debugging_digikol->ShowOnDebug('luego del encabezado.....curr_start_y ' . $curr_start_y . ' <br>');                         
	my $proforma;
    my $tot_proforma_bruto = 0;
    my $tot_proforma_dto = 0;
    my $tot_proforma_neto = 0;
    my $tot_proforma_bruto_fmt  = ""; 
    my $tot_proforma_dto_fmt  = ""; 
    my $tot_proforma_neto_fmt = ""; 

    my $tot_parada_bruto = 0;
    my $tot_parada_dto = 0;
    my $tot_parada_neto = 0;
    my $tot_parada_bruto_fmt  = ""; 
    my $tot_parada_dto_fmt  = ""; 
    my $tot_parada_neto_fmt = ""; 

    my $item_dto     = "";
    my $item_total   = "";
    my $descuento_visible_real = "";
    my $precio_total_neto      = "";
    my $parada_anterior        = 0;
    my $parada_rec  = "";
    my $linea   = 0;
    my $fecha_ingreso = ""; 
    my $fecha_salida  = ""; 
    my $dias_puerto   = "";    
	my $subtotales;
    
    $curr_start_y = $curr_start_y - 10 ;
    my $next_page_start_y = 655; #$curr_start_y ;
	   
    $$proforma[$linea++] = ['Puerto','Items', 'USD'];
           
	my $puerto = "";		
    for (my $x_itemsgen=0; $x_itemsgen<$cantitemsgen; $x_itemsgen++)
    {	 	
                                     
        $item_dto = Std::Numero->new($arregloitemsgen->[$x_itemsgen]{'descuento_visible_real'}); 
		 $Std::Config::debugging_digikol->ShowOnDebug('Precio neto item ' . $arregloitemsgen->[$x_itemsgen]{'precio_neto_total'} . ' <br>');
        $item_total = Std::Numero->new($arregloitemsgen->[$x_itemsgen]{'precio_neto_total'}); 
		if ( !$arregloitemsgen->[$x_itemsgen]{'puerto_gral'})
		{
			$puerto = "";
		}else{
			$puerto = $arregloitemsgen->[$x_itemsgen]{'puerto_gral'};
		}	
            
        $$proforma[$linea] = [	$puerto, 
								$arregloitemsgen->[$x_itemsgen]{'desc_item'} , 
								$item_total->FormatoNumero('DECIMAL',2)
                                ];
        $tot_proforma_neto  += $item_total->FormatoNumero('DECIMAL',2) ;

        $linea++;

    }                        

	           
    $Std::Config::debugging_digikol->ShowOnDebug('llamada a additemtable con curr_start_y: ' . $curr_start_y . ' <br>');                         
    $Std::Config::debugging_digikol->ShowOnDebug('llamada a additemtable con next_page_start_y: ' . $next_page_start_y . ' <br>');                                      
  ## GENERO LLAMADA A TABLA             
   ($curr_page, $curr_start_y) = addItemTable ($pdftable,$pdf, $curr_page, $proforma, 
													$v_nro_proforma, $curr_start_y, $next_page_start_y, $obj_operacion->getProperty('id_sucursal'));

   	 

    $Std::Config::debugging_digikol->ShowOnDebug('Pagina: ' . $curr_page . ' <br>');                         
    $Std::Config::debugging_digikol->ShowOnDebug('current_start_y: ' . $curr_start_y . ' <br>');                         
	$curr_start_y = $curr_start_y - 20 ;
	
	$$subtotales[0] = ['Total', $tot_proforma_neto];
    	
    ## GENERO LLAMADA A TABLA
    $Std::Config::debugging_digikol->ShowOnDebug('llamada a additemtable con curr_start_y: ' . $curr_start_y . ' <br>');                         
    $Std::Config::debugging_digikol->ShowOnDebug('llamada a additemtable con next_page_start_y: ' . $next_page_start_y . ' <br>');                                      
    ($curr_page, $curr_start_y) = addSubtotalTable ($pdftable, $pdf, $curr_page, $subtotales, 
														$v_nro_proforma, $curr_start_y, $next_page_start_y, $obj_operacion->getProperty('id_sucursal'));

												
    $Std::Config::debugging_digikol->ShowOnDebug('Pagina: ' . $curr_page . ' <br>');                         
    $Std::Config::debugging_digikol->ShowOnDebug('current_start_y: ' . $curr_start_y . ' <br>');  

  $Std::Config::debugging_digikol->ShowOnDebug('Bot:  ' . $curr_start_y . '<br>');                         
  $curr_start_y = $curr_start_y - 10 ;
  $Std::Config::debugging_digikol->ShowOnDebug('Antes de ver la diferencia de agrego lineas: ' . $curr_start_y . '<br>');  

  $Std::Config::debugging_digikol->ShowOnDebug('Antes de imprimir el disclaimer: ' . $curr_start_y . '<br>'); 
	
   ## Sección Pie de página
    my $bodydisclaimer ; 
	$Std::Config::debugging_digikol->ShowOnDebug('DISCLAIMER 1: ' . $Ope::Config::txt_disclaimer1 . ' <br>'); 
	$Std::Config::debugging_digikol->ShowOnDebug('DISCLAIMER 2: ' . $Ope::Config::txt_disclaimer2 . ' <br>'); 
	$$bodydisclaimer [0] = [ $Ope::Config::txt_disclaimer1 . ' ' . 
							  $Ope::Config::txt_disclaimer2 ]; 
	  
	($curr_page, $curr_start_y) = printDisclaimer($pdftable, $pdf, $curr_page, $bodydisclaimer,
											110, $next_page_start_y);
    
#  ( my $arreglopuertos, my $cantpuertos , my $txt_errores) = $obj_operacion->GetDatosPuertosOperacion();
  
	
  $pdf->saveas();

  return $archivo;
}

sub addItemTable {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $proforma 	= shift;
	   my $nro_proforma	= shift;
       my $start_y  	= shift;
       my $next_start_y = shift;    
       my $id_sucursal	= shift;    

$Std::Config::debugging_digikol->ShowOnDebug(' addItemTable page ' . $page . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' addItemTable start_y ' . $start_y . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' addItemTable Proximo start_h ' . (616 - ( 676 - $start_y)) . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' addItemTable next_start_y ' . $next_start_y . ' <br>');                         
 # build the table layout
 
 # Esto es para que si en algun momento la tabla se va a 
 # crear debajo del area de impresion le demos un inicio 
 # FGBM
 if ( $start_y <= 100 ) {
   $start_y = $next_start_y;
   $page    =  $pdf->page();
 }
 my $start_h = (626 - ( 676 - $start_y)); 
# if ($start_h <= 20) {
#    $start_h = 20;
# }
$Std::Config::debugging_digikol->ShowOnDebug(' addItemTable NUEVO Proximo page ' . $page  . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' addItemTable NUEVO Proximo start_h ' . $start_h  . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' addItemTable NUEVO proforma ' . $proforma . ' <br>');                         

 (my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $proforma,
         x => 18/mm,   # 50
         -w => 175/mm,    # 495 
         start_y => $start_y,
         next_y  => $next_start_y,
         ##-start_h => 400,
         # 676 Es la posicion de Inicio de Todas las Paginas
         # 616 es todo lo que quiero imprimir en cada pagina
         -start_h => $start_h, #616 - ( 676 - $start_y),
         next_h  => 500,
         # some optional params
         -padding => 2,
         padding_right => 2,
		 draw_border => 'all',
#         padding_bottom => 5,
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
		new_page_func => sub {   ## AddItem
						my $next_page = $pdf->page();
						$next_page->mediabox('A4');
						my $pdftable 	= new PDF::Table;

						my $curr_page;
						my $pages_spanned;
						my $curr_start_y;
						my $font_size     = 8; 
						my $head_page;
						my $result = "";
	
	
		
						# Si se quiere el LOGO descomentar esta seccion
						my $photo = $next_page->gfx;
						 die("No pudo abrir el archivo: $!") unless -e $logo;
						 my $photo_file = $pdf->image_gif($logo);
						 if ($id_sucursal eq 1){
							$photo->image( $photo_file, 18 / mm, 234 / mm, 43 / mm, 49 / mm );
						 }else{
							$photo->image( $photo_file, 20 / mm, 260 / mm, 37 / mm, 17 / mm );
						}
						# FIN Si se quiere el LOGO descomentar esta seccion
	 
	
						$$head_page[0] = ['', '' ];
						$$head_page[1] = ['', '' ];
						$$head_page[2] = ['', 'PRO-FORMA D/A' ];
						$$head_page[3] = ['', '' ];
						$$head_page[4] = ['', $nro_proforma ];
						 
						 
						# build the table layout
						($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
							 # required params
							 $pdf,
							 $next_page,
							 $head_page,
							 x => 70/mm,
							 -w => 140/mm,
							 start_y => 285/mm, #795
							 next_y  => 285/mm,
							 -start_h => 50/mm,
							 next_h  => 50/mm,
							 # some optional params
							 -padding => .5,
							 padding_right => .5,
							 # Con white no se ven las lineas
							 border_color => 'white',
							# background_color_odd  => 'lightblue',
							# background_color_even => "#CCCCCC", #cell background color for even rows
							 header_props          => { 
								 bg_color   => "#FFFFFF",
								 font       => $pdf->corefont("Arial Bold", -encoding => "latin1"),
								 font_size  => 8,
								 #font_color => "#006600",
								 repeat     => 1,
							 },
							 column_props => [
								{
									min_w => 100,
									justify => "center",
									font => $pdf->corefont("Arial", -encoding => "latin1"),
									font_size => $font_size,
									#font_color=> 'white',
									#background_color => '#8CA6C5',
								},
								{
									min_w => 40,
									justify => "left",
									font => $pdf->corefont("Arial", -encoding => "latin1"),
									font_size => $font_size,
									#font_color=> 'white',
									#background_color => '#8CA6C5',
								},
							 ],
							 cell_props => [
							   [#This is the first(header) row of the table and here wins header_props
							   ],
							   [#Row 2 
								],
							   [#Row 3
										{},
										{background_color => 'grey', justify => "center",	},
							   ],
								# etc.
							 ],
						);
						return $next_page;
					},
            header_props          => { 
             font_color => "black",
			 bg_color	=> "white",
             font       => $pdf->corefont("Arial-Bold", -encoding => "utf8"),
             font_size  => 8,
             repeat     => 1,
         },
         column_props => [
            
            {
                ##min_w => 130,
				min_w => 3/mm,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => 8,
                },
            
            {
				min_w => 70/mm,
                justify => "left",
				font_size => 8
            },
            {
				min_w => 8/mm,
                justify => "right",
				font_size => 8
                },
            
         ],
         cell_props => [ 
         ],
  );

  $Std::Config::debugging_digikol->ShowOnDebug('EndPAge:  ' . $end_page . '<br>');                         
  $Std::Config::debugging_digikol->ShowOnDebug('PagesSpanned:  ' . $pages_spanned . '<br>');                         
  $Std::Config::debugging_digikol->ShowOnDebug('table_bot_y:  ' . $table_bot_y . '<br>');                         
  return ($end_page, $table_bot_y);
}

sub addSubtotalTable {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $proforma 	= shift;
	   my $nro_proforma	= shift;
       my $start_y  	= shift;
       my $next_start_y = shift;    
	   my $id_sucursal  = shift;    
$Std::Config::debugging_digikol->ShowOnDebug(' addSubtotalTable page ' . $page . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' addSubtotalTable start_y ' . $start_y . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' addSubtotalTable Proximo start_h ' . (616 - ( 676 - $start_y)) . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' addSubtotalTable next_start_y ' . $next_start_y . ' <br>');                         
 # build the table layout
  if ( $start_y <= 100 ) {
   $start_y = $next_start_y;
   $page    =  $pdf->page();
 }
 my $start_h = (626 - ( 676 - $start_y)); 

$Std::Config::debugging_digikol->ShowOnDebug(' addSubtotalTable NUEVO Proximo page ' . $page  . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' addSubtotalTable NUEVO Proximo start_h ' . $start_h  . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' addSubtotalTable NUEVO proforma ' . $proforma . ' <br>');                         

 (my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $proforma,
         x => 18/mm,   # 50
         -w => 175/mm,    # 495 
         start_y => $start_y,
         next_y  => $next_start_y,
         ##-start_h => 400,
         # 676 Es la posicion de Inicio de Todas las Paginas
         # 616 es todo lo que quiero imprimir en cada pagina
         -start_h => $start_h, #616 - ( 676 - $start_y),
         next_h  => 500,
         # some optional params
         -padding => 2,
         padding_right => 2,
		 ##draw_border => 'none',
#         padding_bottom => 5,
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
		new_page_func => sub {   ## AddSubTotalTable
						my $next_page = $pdf->page();
						$next_page->mediabox('A4');
						my $pdftable 	= new PDF::Table;

						my $curr_page;
						my $pages_spanned;
						my $curr_start_y;
						my $font_size     = 8; 
						my $head_page;
						my $result = "";
	
	
		
						# Si se quiere el LOGO descomentar esta seccion
						my $photo = $next_page->gfx;
						 die("No pudo abrir el archivo: $!") unless -e $logo;
						 my $photo_file = $pdf->image_gif($logo);
						 if ($id_sucursal eq 1){
							$photo->image( $photo_file, 18 / mm, 234 / mm, 43 / mm, 49 / mm );
						 }else{
							$photo->image( $photo_file, 20 / mm, 260 / mm, 37 / mm, 17 / mm );
						 }						# FIN Si se quiere el LOGO descomentar esta seccion 
	
						$$head_page[0] = ['', '' ];
						$$head_page[1] = ['', '' ];
						$$head_page[2] = ['', 'PRO-FORMA D/A' ];
						$$head_page[3] = ['', '' ];
						$$head_page[4] = ['', $nro_proforma ];
						 
						 
						# build the table layout
						($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
							 # required params
							 $pdf,
							 $next_page,
							 $head_page,
							 x => 70/mm,
							 -w => 140/mm,
							 start_y => 285/mm, #795
							 next_y  => 285/mm,
							 -start_h => 50/mm,
							 next_h  => 50/mm,
							 # some optional params
							 -padding => .5,
							 padding_right => .5,
							 # Con white no se ven las lineas
							 border_color => 'white',
							# background_color_odd  => 'lightblue',
							# background_color_even => "#CCCCCC", #cell background color for even rows
							 header_props          => { 
								 bg_color   => "#FFFFFF",
								 font       => $pdf->corefont("Arial Bold", -encoding => "latin1"),
								 font_size  => 8,
								 #font_color => "#006600",
								 repeat     => 1,
							 },
							 column_props => [
								{
									min_w => 100,
									justify => "center",
									font => $pdf->corefont("Arial", -encoding => "latin1"),
									font_size => $font_size,
									#font_color=> 'white',
									#background_color => '#8CA6C5',
								},
								{
									min_w => 40,
									justify => "left",
									font => $pdf->corefont("Arial", -encoding => "latin1"),
									font_size => $font_size,
									#font_color=> 'white',
									#background_color => '#8CA6C5',
								},
							 ],
							 cell_props => [
							   [#This is the first(header) row of the table and here wins header_props
							   ],
							   [#Row 2 
								],
							   [#Row 3
										{},
										{background_color => 'grey', justify => "center",	},
							   ],
							    [#Row 4
								],
								 [#Row 5 
								],
								# etc.
							 ],
						);
						return $next_page;
					},
         header_props          => { 
             font_color => "black",
			 bg_color	=> "white",
             font       => $pdf->corefont("Arial-Bold", -encoding => "utf8"),
             font_size  => 8,
             repeat     => 1,
         },
         column_props => [
            
            {
                min_w => 45/mm,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => 8,
                },
            
             {
				min_w => 120/mm,
                justify => "right",
				font_size => 8,
             },
            
            
         ],
         cell_props => [
			
         ],
  );

  $Std::Config::debugging_digikol->ShowOnDebug('EndPAge:  ' . $end_page . '<br>');                         
  $Std::Config::debugging_digikol->ShowOnDebug('PagesSpanned:  ' . $pages_spanned . '<br>');                         
  $Std::Config::debugging_digikol->ShowOnDebug('table_bot_y:  ' . $table_bot_y . '<br>');                         
  return ($end_page, $table_bot_y);
}

sub printDisclaimer {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $disclaimer 	= shift;
       my $start_y  	= shift;
       my $next_start_y = shift;    

                         
 # build the table layout
 
 # Esto es para que si en algun momento la tabla se va a 
 # crear debajo del area de impresion le demos un inicio 
 # FGBM
 if ( $start_y <= 60 ) {
   $start_y = $next_start_y;
   $page    =  $pdf->page();
 }
 my $start_h = (626 - ( 676 - $start_y)); 
# if ($start_h <= 20) {
#    $start_h = 20;
# }
$Std::Config::debugging_digikol->ShowOnDebug(' printDisclaimer NUEVO Proximo page ' . $page  . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' printDisclaimer NUEVO Proximo start_h ' . $start_h  . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' printDisclaimer NUEVO disclaimer ' . $disclaimer . ' <br>');                         

 (my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $disclaimer,
         x => 18/mm,   # 50
         -w => 175/mm,    # 495 
         start_y => $start_y,
         next_y  => $next_start_y,
         ##-start_h => 400,
         # 676 Es la posicion de Inicio de Todas las Paginas
         # 616 es todo lo que quiero imprimir en cada pagina
         -start_h => $start_h, #616 - ( 676 - $start_y),
         next_h  => 500,
         # some optional params
         -padding => 2,
         padding_right => 2,
		 draw_border => 'vline',
		 border_color => 'white',
#         padding_bottom => 5,
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
		header_props          => { 
             font_color => "black",
			 bg_color	=> "white",
             font       => $pdf->corefont("Arial", -encoding => "utf8"),
             font_size  => 6,
             repeat     => 1,
         },
         column_props => [
            
            {
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => 6,
                },
         
         ],
         cell_props => [
			
         ],
  );

  $Std::Config::debugging_digikol->ShowOnDebug('EndPAge:  ' . $end_page . '<br>');                         
  $Std::Config::debugging_digikol->ShowOnDebug('PagesSpanned:  ' . $pages_spanned . '<br>');                         
  $Std::Config::debugging_digikol->ShowOnDebug('table_bot_y:  ' . $table_bot_y . '<br>');                         
  return ($end_page, $table_bot_y);
}

sub addVesselTable {
    my $pdftable 	= shift;
    my $pdf      	= shift;
    my $page     	= shift;
    my $barco_data 	= shift;
    my $start_y  	= shift;
    my $next_start_y = shift;    


$Std::Config::debugging_digikol->ShowOnDebug(' addVesselTable page ' . $page . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' addVesselTable start_y ' . $start_y . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' addVesselTable Proximo start_h ' . (616 - ( 676 - $start_y)) . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' addVesselTable next_start_y ' . $next_start_y . ' <br>');                         
 # build the table layout
 
 # Esto es para que si en algun momento la tabla se va a 
 # crear debajo del area de impresion le demos un inicio 
 # FGBM
 if ( $start_y <= 100 ) {
   $start_y = $next_start_y;
   $page    =  $pdf->page();
 }
 my $start_h = (626 - ( 676 - $start_y)); 
# if ($start_h <= 20) {
#    $start_h = 20;
# }
$Std::Config::debugging_digikol->ShowOnDebug(' addItemTable NUEVO Proximo page ' . $page  . ' <br>');                         
$Std::Config::debugging_digikol->ShowOnDebug(' addItemTable NUEVO Proximo start_h ' . $start_h  . ' <br>');                         
                       

 (my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $barco_data,
         x => 18/mm,
         -w => 175/mm,
         start_y => $start_y,
         next_y  => $next_start_y,
         ##-start_h => 400,
         # 676 Es la posicion de Inicio de Todas las Paginas
         # 616 es todo lo que quiero imprimir en cada pagina
         -start_h => $start_h, #616 - ( 676 - $start_y),
         next_h  => 500,
         # some optional params
         -padding => 2,
         padding_right => 2,
#         padding_bottom => 5,
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
		header_props          => { 
             font_color => "black",
			 bg_color	=> "white",
             font       => $pdf->corefont("Arial-Bold", -encoding => "utf8"),
             font_size  => 8,
             repeat     => 1,
         },
         column_props => [
            
            {
                min_w => 120,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => 8,
                },
            
            {
				min_w => 10,
                justify => "center",
				font_size => 8
            },
            { 	
				min_w => 10,
                justify => "center",
				font_size => 8
                },
            { 
				min_w => 10,
                justify => "center",
				font_size => 8
            },
         ],
         cell_props => [ 
         ],
  );

  $Std::Config::debugging_digikol->ShowOnDebug('EndPAge:  ' . $end_page . '<br>');                         
  $Std::Config::debugging_digikol->ShowOnDebug('PagesSpanned:  ' . $pages_spanned . '<br>');                         
  $Std::Config::debugging_digikol->ShowOnDebug('table_bot_y:  ' . $table_bot_y . '<br>');                         
  return ($end_page, $table_bot_y);
}

sub   printEncabezado {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $encabezado	= shift; 
	   my $encabezado2 	= shift;
	   my $encabezado3	= shift;
       my $logo     	= shift;
       my $id_sucursal 	= shift;

   $Std::Config::debugging_digikol->ShowOnDebug('Agrego el logo  <br>');                         

    my $photo = $page->gfx;
    ##die("No pudo abrir el archivo: $!") unless -e $logo;
    my $photo_file = $pdf->image_gif($logo);
    #$photo->image( $photo_file, 125 / mm, 270 / mm, 50 / mm, 18 / mm );
	if ($id_sucursal eq 1){
		$photo->image( $photo_file, 18 / mm, 234 / mm, 43 / mm, 49 / mm );
	}else{
		$photo->image( $photo_file, 20 / mm, 260 / mm, 37 / mm, 17 / mm );
	}
         

    my $curr_start_y  = 0;
    my $pages_spanned = 0;
    my $curr_page    = $page; 
	my $font_size = 8;
    
      
    ($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $encabezado,
         x => 70/mm,
         -w => 140/mm,    
         start_y => 285/mm, #795  - 285
         next_y  => 285/mm,
         -start_h => 50/mm,
         next_h  => 50/mm,
		 #row_height => 8,
         # some optional params
         -padding => .5,
         padding_right => .5,
		 # Con white no se ven las lineas
		 #border_color => 'white',
		 draw_border => 'none',
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
         header_props          => { 
              bg_color   => "white",
			  font       => $pdf->corefont("Arial Bold", -encoding => "latin1"),
              font_size  => $font_size,
              font_color => "black",
			  draw_border => 'none',
			  
#             repeat     => 1,
        },
         column_props => [
            {
                min_w => 100,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
               
            },
            {
                min_w => 40,
                justify => "center",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },

         ],
		 cell_props => [
           [#This is the first(header) row of the table and here wins header_props
				
           ],
           [#Row 2
				
           ],
           [#Row 3
				{},
				{background_color => 'grey', justify => "center",	},
				
           ],
           [#Row 4
           ],
#           # etc.
         ],
        
    );

	 # Tabla direccion empresa - fecha.
    ($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $encabezado2,
         x => 18/mm,
         -w => 300/mm,    
         start_y => 250/mm, #795  - 285
         next_y  => 250/mm,
         -start_h => 50/mm,
         next_h  => 50/mm,
		 #row_height => 8,
         # some optional params
         -padding => .1,
         padding_right => .1,
		 # Con white no se ven las lineas
		 #border_color => 'white',
		 draw_border => 'none',
		 max_word_length=> 40,   
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
#         header_props          => { 
#             bg_color   => "#FFFFFF",
#             font       => $pdf->corefont("Arial Bold", -encoding => "latin1"),
#             font_size  => 14,
#             #font_color => "#006600",
#             repeat     => 1,
#         },
         column_props => [
            {
                min_w => 100,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
            {
                min_w => 40,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },

         ],
         cell_props => [
           [#This is the first(header) row of the table and here wins header_props
           ],
           [#Row 2 
           ],
           [#Row 3
           ],
           [#Row 4
           ],
#           # etc.
         ],
    );

	 # Tabla empresa cliente
    ($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $encabezado3,
         x => 18/mm,
         -w => 300/mm,    
         start_y => 229/mm, #795  - 285
         next_y  => 229/mm,
         -start_h => 50/mm,
         next_h  => 50/mm,
		 #row_height => 8,
         # some optional params
         -padding => .1,
         padding_right => .1,
		 # Con white no se ven las lineas
		 #border_color => 'white',
		 draw_border => 'none',
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
#         header_props          => { 
#             bg_color   => "#FFFFFF",
#             font       => $pdf->corefont("Arial Bold", -encoding => "latin1"),
#             font_size  => 14,
#             #font_color => "#006600",
#             repeat     => 1,
#         },
         column_props => [
            {
                min_w => 300,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
            
         ],
         cell_props => [
           [#This is the first(header) row of the table and here wins header_props
           ],
           [#Row 2 
           ],
           [#Row 3
           ],
           [#Row 4
           ],
#           # etc.
         ],
    );
   $Std::Config::debugging_digikol->ShowOnDebug('Curr_page luego del encabezado:   ' . $curr_page . '<br>'); 
   $Std::Config::debugging_digikol->ShowOnDebug('Curr_start_y luego del encabezado:   ' . $curr_start_y . '<br>');    
   $Std::Config::debugging_digikol->ShowOnDebug('Fin Encabezado <br>');                         

  return ($curr_page, $curr_start_y);

}    
    
    
    
sub   getEncabezado {
    my $obj_operacion = shift;
    
    my $encabezadoBuque;
	
	my $result = "";
	my $buque	= Ope::Buque->new($obj_operacion->{'CONEXION'},$obj_operacion->getProperty('id_buque'));
	
	my $arreglo_puerto;
	my $dias_puerto = 0;
	my $puerto		= "";
	my $terminal	= "";
	

	$$encabezadoBuque[0] = ['Vessel', $buque->getProperty('nombre'), '', ''];

	(my $arreglopuertos, my $cantpuertos, my $errores) = $obj_operacion->GetDatosPuertosOperacion('','FECHA');
	 $Std::Config::debugging_digikol->ShowOnDebug('txterroresGetDatosPuertos:  ' . $errores . '<br>');  
	# Recorro los puertos
	# if ( $cantpuertos gt 3 )
	# {	
		# $result = " No se puede imprimir la proforma porque hay más de 3 puertos en la misma";
		# return ( $result, $encabezadoBuque);
	# }
	if ( $cantpuertos gt 3 )
	{	
		$cantpuertos = 3
	}
	# else{	
		
	for ( my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
		{
		
		 $Std::Config::debugging_digikol->ShowOnDebug('ArregloPuerto -- Puerto' . 
												$arreglopuertos->[$x_puertos]{'puerto'} . '<br>'); 
		 # Calculo Cantidad de Dias en el puerto
            $arreglo_puerto->[$x_puertos]{'fecha_ingreso'} = 
						Std::Fecha->new($arreglopuertos->[$x_puertos]->{'entrada_real'}); 
            $arreglo_puerto->[$x_puertos]{'fecha_salida'}  = 
						Std::Fecha->new($arreglopuertos->[$x_puertos]->{'salida_real'}); 
						
			$dias_puerto = 	$arreglo_puerto->[$x_puertos]{'fecha_salida'}->restofecha($arreglo_puerto->[$x_puertos]{'fecha_ingreso'});
			if ( !$dias_puerto )
			{
				 $arreglo_puerto->[$x_puertos]{'dias_puerto'}   =  " " ;
			} else {	
				$arreglo_puerto->[$x_puertos]{'dias_puerto'}   =  $dias_puerto . ' days';
			}			;
			$puerto = $arreglopuertos->[$x_puertos]{'puerto_gral'};
			if ( !$puerto )
			{
				$puerto = " ";
			}	
			$arreglo_puerto->[$x_puertos]{'puerto'}	  	  = $puerto;
			$terminal = $arreglopuertos->[$x_puertos]{'terminal'};
			if ( !$terminal )
			{
				$terminal = " ";
			}	
			$arreglo_puerto->[$x_puertos]{'terminal'}	  = $terminal;
		
		}
	###}		
	$$encabezadoBuque[1] = ['Port', 	$arreglo_puerto->[0]{'puerto'}, 
								$arreglo_puerto->[1]{'puerto'} ,
								$arreglo_puerto->[2]{'puerto'} ];
	$$encabezadoBuque[2] = ['Berth',	$arreglo_puerto->[0]{'terminal'},
								$arreglo_puerto->[1]{'terminal'}, 
								$arreglo_puerto->[2]{'terminal'} ];
	$$encabezadoBuque[3] = ['Permanence', $arreglo_puerto->[0]{'dias_puerto'}  , 
									 $arreglo_puerto->[1]{'dias_puerto'} , 
									 $arreglo_puerto->[2]{'dias_puerto'}  ];
	$$encabezadoBuque[4] = ['Currency', 'USD', '', ''];
	     
    $Std::Config::debugging_digikol->ShowOnDebug('Proforma: ' . $$encabezadoBuque[1] . '<br>');                         
    
    return ($result, $encabezadoBuque);
}    

sub my_new_page_func {

	my $encabezado	= shift;
	 
	
	my $next_page = $pdf->page();
	$next_page->mediabox('A4');
	my $pdftable 	= new PDF::Table;

	my $curr_page;
	my $pages_spanned;
	my $curr_start_y;
	my $font_size     = 10; 
	my $head_page;
	my $result = "";
	
	
		
     # Si se quiere el LOGO descomentar esta seccion
     my $photo = $next_page->gfx;
     die("No pudo abrir el archivo: $!") unless -e $logo;
     my $photo_file = $pdf->image_gif($logo);
	##$photo->image( $photo_file, 20 / mm, 260 / mm, 37 / mm, 17 / mm );
     # FIN Si se quiere el LOGO descomentar esta seccion
	 
	#$$encabezado[5] = [ $sucursal_aux->getProperty('beneficiario'), 'Nbr.:  ' . $anio . '/' . 
	#										$sucursal_aux->getProperty('nro_proforma')];
	 
	 $$head_page[0] = ['', '' ];
	 $$head_page[1] = ['', '' ];
	 $$head_page[2] = ['', '' ];
	 $$head_page[3] = ['', 'PRO-FORMA D/A' ];
	 $$head_page[4] = ['', '' ];
	 
	 
    # build the table layout
    ($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
         # required params
         $pdf,
         $next_page,
         $head_page,
         x => 70/mm,
         -w => 140/mm,
         start_y => 285/mm, #795
         next_y  => 285/mm,
         -start_h => 50/mm,
         next_h  => 50/mm,
         # some optional params
         -padding => .5,
         padding_right => .5,
		 # Con white no se ven las lineas
		 border_color => 'white',
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
         header_props          => { 
             bg_color   => "#FFFFFF",
             font       => $pdf->corefont("Arial Bold", -encoding => "latin1"),
             font_size  => 8,
             #font_color => "#006600",
             repeat     => 1,
         },
         column_props => [
            {
                min_w => 100,
                justify => "center",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
            {
                min_w => 40,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
         ],
         cell_props => [
           [#This is the first(header) row of the table and here wins header_props
           ],
           [#Row 2 
           ],
            # etc.
         ],
    );
	return $next_page;
}


sub   getEncabezadoPuerto {
    my $id_puerto   = shift;
    my $puerto      = shift;
    my $id_terminal = shift;
    
    
    my $encabezado_puerto;

	
	$$encabezado_puerto[0] = ['Port', $puerto];

	
	$$encabezado_puerto[2] = ['Days', ''];


    # Traigo descripcion de la terminal
    my $terminal = "";
    my $queryst="";
    
    if ( $id_terminal eq "" ){
            $terminal = 'Terminal Desconocida';    
    }else{        
	    
	    $queryst.=" SELECT 	descripcion ";
	    $queryst.=" FROM isa_terminales it ";
	    $queryst.=" WHERE it.id_terminal =" . $id_terminal;
	    $queryst.=" AND   it.id_puerto   = '" . $id_puerto . "'";
	
	    my $queryterminal= Std::Query->new($conexionbd->conexion());
	    my $terminal_rec  = $queryterminal->queryrecord($queryst);
	    my $terminal = $terminal_rec->{'descripcion'};
	
	}
	$$encabezado_puerto[3] = ['Terminal', $terminal];
     
    $Std::Config::debugging_digikol->ShowOnDebug('Proforma: ' . $encabezado_puerto . '<br>');                         
    
    return $encabezado_puerto;
}    
sub presento_pantalla {
    my $archivo = shift;
    
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	my $pantalla = "<br><br>Para visualizar la Proforma haga <a href=\"" . $archivo . "\">Click Aquí</a>";
	
	
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Impresion Proforma');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}