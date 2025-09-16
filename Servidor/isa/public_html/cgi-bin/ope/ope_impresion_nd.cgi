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


my $curr_page_num=1;
my $pdf;
my $logo;
my $encabezado ; 

my $param 			    	= Std::Parametros->new();
my $id_preliquidacion           	= $param->getparam("id_preliquidacion");

#
# PROGRAMA PRINCIPAL 
#
my $nro_proforma 	= $forminput->getfield('nro_proforma');
my $id_banco 		= $forminput->getfield('id_banco');
my $archivo = generar_pdf($id_banco, $nro_proforma, $id_preliquidacion);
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
	my $id_banco			= shift;
	my $nro_proforma		= shift;
	my $id_preliquidacion	= shift;
    
	$Std::Config::debugging_digikol->ShowOnDebug('BANCO:  ' . $id_banco . ' <br>');   
    my $pdftable = new PDF::Table;
	my $result = "";
 
    my $directorio = $Std::Config::DirImpresiones;
	
	
	my $conexionbd = Std::BD->conecto(); 
	my $query      = Std::Query->new( $conexionbd->conexion() );
    my $queryst = "";

	my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(), $id_preliquidacion);
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $obj_pl->getProperty('id_sucursal'));


        
	$queryst.="SELECT nro_pedido
				from isa_liquidaciones
				where id_preliquidacion = '".$id_preliquidacion."'";
	
	my $query_rec = $query->queryrecord($queryst);

	my $nro_pedido = $query_rec->{'nro_pedido'};

    if (!$nro_pedido)
    {
        $result = "No existe pedido!. ";
        return $result;
    }
    my $obj_ped =  Tango::PED->new($conexionbd->conexion(), $sucursal_aux->getProperty('id_sucursal'), $nro_pedido);
	
    my $queryst = "";
        
	$queryst.="SELECT n_comp, a.cod_client, t_comp, razon_soci, domicilio + ' ' + localidad as domicilio, cuit
				from ".	$sucursal_aux->getProperty('dblink') . $Tango::Config::tablapedidosfacturas." a
				join ".	$sucursal_aux->getProperty('dblink') . $Tango::Config::tablaclientes." b on a.cod_client = b.cod_client
				where nro_pedido = '".$nro_pedido."'";
	
	my $query_rec = $query->queryrecord($queryst);

	my $n_comp 		= $query_rec->{'n_comp'};
	my $cod_client 	= $query_rec->{'cod_client'};
	my $t_comp 		= $query_rec->{'t_comp'};
	my $razon_soci 	= $query_rec->{'razon_soci'};
	my $domicilio 	= $query_rec->{'domicilio'};
	my $cuit 		= $query_rec->{'cuit'};
	

    #my $queryst = "";
        
	#$queryst.="SELECT leyenda_5, leyenda_3, leyenda_2
	#			from ".	$sucursal_aux->getProperty('dblink') . $Tango::Config::tablapedidoscab." a
	#			where nro_pedido = '".$nro_pedido."'";
	
	#my $query_rec = $query->queryrecord($queryst);

	my $leyenda5 	= $obj_ped->getProperty('BUQUE');
	my $leyenda3 	= $obj_ped->getProperty('FECHAS');
	my $leyenda2 	= $obj_ped->getProperty('PUERTO');

    my $queryst = "";
    my $fechaaux = Std::Fecha->new();
		
	$queryst.="SELECT ".$fechaaux->getSqlServerSelect('fecha_emis', 'fecha_emis').", unidades
				from ".	$sucursal_aux->getProperty('dblink') . $Tango::Config::tablarecibos." a
				where n_comp = '".$n_comp."'  
				and cod_client = '".$cod_client."'  
				and t_comp = '".$t_comp."'  
				";
	
	my $query_rec = $query->queryrecord($queryst);

	my $fecha_emis 	= $query_rec->{'fecha_emis'};
	my $unidades 	= $query_rec->{'unidades'};

	my $n_comp_x = substr($n_comp, 1);	
	
	my $letra_comp = 'X';
	
		
	$n_comp_x = $letra_comp.$n_comp_x;
	
    my $archivo    = $directorio . "/" . $n_comp_x . ".pdf";
 
   $pdf = new PDF::API2(-file => $archivo);
   my $page = $pdf->page();
   $pdf->mediabox('A4');
   # A4 as defined by PDF::API2 is h=842 w=545 for portrait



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
   my $encabezado4;
   my $encabezado5;
   my $encabezado6;

	$$encabezado[0] = [$n_comp_x];
    $$encabezado[1] = [$fecha_emis];


	$$encabezado2[0] = [$razon_soci]; ##['Bank Transfer Details:', '']
	$$encabezado2[1] = [''];
	$$encabezado2[2] = [$domicilio];
	$$encabezado2[3] = [''];
	$$encabezado2[4] = [$cuit];

	
	
	$$encabezado3[0]= ['M/V '.$leyenda5.'           '.$leyenda3.'          '.$leyenda2.''];


    my $queryst = "";
        
	#$queryst.="SELECT *
	#			from ".	$sucursal_aux->getProperty('dblink') . $Tango::Config::tablapedidosdet." a
	#				left join ".	$sucursal_aux->getProperty('dblink') . $Tango::Config::tablapedidosdetDescripciones." b on a.n_renglon = b.n_renglon AND a.nro_pedido = b.n_comp
	#			where nro_pedido = '".$nro_pedido."'  
	#			";
	$obj_ped->getPedidoApi();
	#my $querylineas	= Std::Query->new($conexionbd->conexion());
	#$querylineas->querymultiple($queryst);		
	#my $arreglolineas	= $querylineas->getfilas();		   
	my $cant   	= $obj_ped->getMaxLine();
	my $total = 0;
	
	for (my $x=0; $x<$cant; $x++)
	 {
		
		my $content="";
		my $numero = Std::Numero->new($obj_ped->getLineProperty('L_PRECIO', $x+1));
		$content=$numero->FormatoNumero('decimal','2');
		
		$total = $total + $content;
		
        my $descrip = "";
        if ((   $obj_ped->getProperty('id_sucursal') eq 7   or 
                $obj_ped->getProperty('id_sucursal') eq 10  or 
                $obj_ped->getProperty('id_sucursal') eq 8)
                        and $obj_pl->getProperty('id_plancuentas')){
		
			### REVISAR!!!!			
			my $plancuentaaux = Ope::PlanCuenta->new( $conexionbd->conexion());
			$plancuentaaux->setProperty('id_plancuentas', $obj_pl->getProperty('id_plancuentas'));
			$descrip = $plancuentaaux->getNombreItemPlanCuentas( $obj_ped->getLineProperty('L_ID_ITEM', $x+1), $obj_ped->getProperty('id_sucursal')); 
			### $content=$ope_aux->getItemXCliente($arregloitemspreliq->[$x_items]{'id_item'},$obj_ped->getProperty('COD_CLIENT'),$obj_ped->getProperty('id_sucursal'));
		}
        if (!$descrip)
            {   $descrip = $obj_ped->getLineProperty('L_R_DESC', $x+1);  }
		
        $descrip =~ s/^\s+//;
        $Std::Config::debugging_digikol->ShowOnDebug("Descripcionxx" . $descrip . "xx...<br> ");
		$$encabezado4[$x] = [($x+1),$descrip,'1.00',$content,$content];

	 }
	
	my $content="";
	my $numero = Std::Numero->new($unidades);
	$content=$numero->FormatoNumero('decimal','2');

	my $content2="";
	my $numero = Std::Numero->new($total);
	$content2=$numero->FormatoNumero('decimal','2');
	 
	if ($content ne $content2){
		&presento_pantalla('',1);
		die "Error: no se puede imprimir este documento porque no coinciden los totales, contactatese con el administrador";
	}
	 
	$$encabezado5[0] = [$content];
	$$encabezado6[0] = [$content];
	

		
   ## GENERO LLAMADA A TABLA             
   ($curr_page, $curr_start_y) = printNroyFecha($pdftable, $pdf, $curr_page, $encabezado, 
													$encabezado2, $encabezado3, $encabezado4, $encabezado5,  $encabezado6);
													

  
	
  $pdf->saveas();

  my $arch_origen = overlayPdf('template_nd.pdf',$archivo,$archivo,'');


  return $arch_origen;
}

sub   printNroyFecha {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $encabezado	= shift; 
	   my $encabezado2 	= shift;
	   my $encabezado3	= shift;
	   my $encabezado4	= shift;
	   my $encabezado5	= shift;
	   my $encabezado6	= shift;


    my $curr_start_y  = 0;
    my $pages_spanned = 0;
    my $curr_page    = $page; 
	my $font_size = 8;
    
      
    ($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $encabezado,
         x => 125/mm,
         -w => 40/mm,    
         start_y => 246 /mm, #795  - 285
         next_y  => 285/mm,
         -start_h => 50/mm,
         next_h  => 50/mm,
		 #row_height => 8,
         # some optional params
         -padding => .5,
         padding_right => .1,
		 # Con white no se ven las lineas
		 #border_color => 'white',
		 draw_border => 'none',
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
         header_props          => { 
              bg_color   => "white",
			  font       => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
              font_size  => 11, 
              font_color => "black", 
			  draw_border => 'none',
			  
#             repeat     => 1,
        },
         column_props => [
            {
                min_w => 20,
                justify => "left",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => 11,
               
            }

         ],
		 cell_props => [
           [#This is the first(header) row of the table and here wins header_props
				
           ],

#           # etc.
         ],
        
    );

	($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $encabezado2,
         x => 35/mm,
         -w => 140/mm,    
         start_y => 201/mm, #795  - 285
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
			  font       => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
              font_size  => $font_size,
              font_color => "black",
			  draw_border => 'none',
			  
#             repeat     => 1,
        },
         column_props => [
            {
                min_w => 150,
                justify => "left",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => $font_size,
               
            },
            {
                min_w => 40,
                justify => "center",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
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
	
	($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $encabezado3,
         x => 20/mm,
         -w => 180/mm,    
         start_y => 172/mm, #795  - 285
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
			  font       => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
              font_size  => $font_size,
              font_color => "black",
			  draw_border => 'none',
			  
#             repeat     => 1,
        },
         column_props => [
            {
                min_w => 100,
                justify => "left",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => $font_size,
               
            },
            {
                min_w => 40,
                justify => "center",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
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
	
	
	($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $encabezado4,
         x => 10/mm,
         -w => 180/mm,    
         start_y => 152/mm, #795  - 285
         next_y  => 285/mm,
         -start_h => 95/mm,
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
			  font       => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
              font_size  => $font_size,
              font_color => "black",
			  draw_border => 'none',
			  
#             repeat     => 1,
        },
         column_props => [
            {
                min_w => 5,
                justify => "left",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => $font_size,
               
            },
            {
                min_w => 250,
                justify => "left",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
			{
                min_w => 5,
                justify => "left",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
			{
                min_w => 10,
                justify => "right",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
			{
                min_w => 10,
                justify => "right",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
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


	
	($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $encabezado5,
         x => 164/mm,
         -w => 170/mm,    
         start_y => 57/mm, #795  - 285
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
			  font       => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
              font_size  => $font_size,
              font_color => "black",
			  draw_border => 'none',
			  
#             repeat     => 1,
        },
         column_props => [
            {
                min_w => 5,
                justify => "right",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => $font_size,
               
            },
            {
                min_w => 250,
                justify => "left",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
			{
                min_w => 5,
                justify => "left",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
			{
                min_w => 10,
                justify => "left",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
			{
                min_w => 10,
                justify => "left",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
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

	($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $encabezado6,
         x => 164/mm,
         -w => 170/mm,    
         start_y => 36/mm, #795  - 285
         next_y  => 300/mm,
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
			  font       => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
              font_size  => $font_size,
              font_color => "black",
			  draw_border => 'none',
			  
#             repeat     => 1,
        },
         column_props => [
            {
                min_w => 5,
                justify => "right",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => $font_size,
               
            },
            {
                min_w => 250,
                justify => "left",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
			{
                min_w => 5,
                justify => "left",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
			{
                min_w => 10,
                justify => "left",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
			{
                min_w => 10,
                justify => "left",
                font => $pdf->corefont("COURIER NEW-Bold", -encoding => "latin1"),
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
  
  
  
  sub overlayPdf {
	my $plantilla 	= shift;
	my $rec_pdf 	= shift;
	my $nombre_pdf	= shift;
	my $id_proceso	= shift;


	my $pdf = PDF::API2->new();
	my $page = $pdf->page();  
	my $gfx = $page->gfx();
	
	# Agarramos la primer y única página de la plantilla
	my $archivo_1 = PDF::API2->open($plantilla);
	my $xo = $pdf->importPageIntoForm($archivo_1, 1);
	# Lo pego a la primer pagina del nuevo pdf
	$gfx->formimage($xo, 10, -25, 1);
	# Agarramos la primer y única página del recibo
	my $archivo_2 = PDF::API2->open($rec_pdf);
	my $xo = $pdf->importPageIntoForm($archivo_2, 0.8);
	# Lo pego a la primer pagina del nuevo pdf
	$gfx->formimage($xo, 50, 0, 1);
	
	my $archivo_unificado  = $Fin::Config::dir_procesados.$nombre_pdf.".".$Fin::Config::ext_img;

	
	
	$pdf->saveas($archivo_unificado);
	
	return $archivo_unificado;
	
}



    



sub presento_pantalla {
    my $archivo = shift;
    my $error = shift;
    
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	my $pantalla;
	if ($error){
		$pantalla = "<br><br>No se ha podido imprimir la ND porque no coinciden los totales del pedido y la factura. Contacte al administrador.";
	}else{
		$pantalla = "<br><br>Para visualizar la ND haga <a href=\"" . $archivo . "\">Click Aquí</a>";
	}
	
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Impresion ND');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}